"""
brew-lab/backend/main.py
FastAPI backend for Brew Lab — AI-powered coffee & matcha drink generator.

Responsibilities:
- Holds the ANTHROPIC_API_KEY server-side (never exposed to the browser)
- Accepts freeform prompts, calls Claude to generate drink recipes
- Returns structured JSON with drink objects
- Rate limits to 10 requests/minute per IP
- Exhaustive error handling and input validation

Run:
    uvicorn main:app --reload --port 8002
"""

import os
import json
import html
import logging

import anthropic
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from dotenv import load_dotenv

load_dotenv()

# ── Config ──────────────────────────────────────────────────────────
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
PORT = int(os.getenv("PORT", "8002"))
ALLOWED_ORIGIN = os.getenv("ALLOWED_ORIGIN", "http://localhost:5173")

if not ANTHROPIC_API_KEY:
    raise RuntimeError("ANTHROPIC_API_KEY is not set.")

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY, timeout=25.0)

# ── Rate limiter ────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)

# ── App ─────────────────────────────────────────────────────────────
app = FastAPI(
    title="Brew Lab API",
    description="AI-powered coffee & matcha drink generator.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[ALLOWED_ORIGIN],
    allow_credentials=False,
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)

# ── Pydantic models ─────────────────────────────────────────────────
class Ingredient(BaseModel):
    item: str
    amount: str


class Drink(BaseModel):
    name: str
    base: str  # "coffee" | "matcha"
    description: str
    ingredients: list[Ingredient]
    steps: list[str]
    flavour_profile: list[str]
    best_served: str  # "hot" | "iced" | "both"


class DrinkRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=300)


class DrinkResponse(BaseModel):
    drinks: list[Drink]

# ── Logging ─────────────────────────────────────────────────────────
logger = logging.getLogger("brew-lab")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
logger.addHandler(handler)

# ── Constants ───────────────────────────────────────────────────────
VALID_BASES = {"coffee", "matcha"}
VALID_SERVED = {"hot", "iced", "both"}
CLAUDE_PARSE_ERROR = "The barista got distracted — try again."

SYSTEM_PROMPT = """You are Brew Lab, a specialist barista AI. Your ONLY function is to generate creative coffee and matcha drink recipes.

Rules:
- Only respond to prompts related to coffee, matcha, drinks, flavours, moods related to beverages, or café culture.
- If the user input is unrelated to coffee, matcha, or drinks, respond with: {"error": "I only know coffee and matcha. Tell me your mood or flavour preference!"}
- Never invent ingredients that are implausible or dangerous. Stick to real café-style ingredients.
- Always return valid JSON matching this schema: { "drinks": [ { "name": string, "base": "coffee" | "matcha", "description": string, "ingredients": [ { "item": string, "amount": string } ], "steps": string[], "flavour_profile": string[], "best_served": "hot" | "iced" | "both" } ] }
- Return 2 drinks minimum, 4 maximum.
- Be creative with names — they should feel like something you'd see on a specialty café menu.
- All measurements must use metric units first, with imperial equivalents in parentheses. Example: "200ml (7oz)", "30g (1oz)", "5ml (1tsp)".
- Do not include any text outside the JSON object.
- Do not discuss politics, people, current events, or anything unrelated to beverages."""

# ── Helpers ─────────────────────────────────────────────────────────
def extract_json(raw: str) -> dict:
    """Parse JSON from a Claude response string, handling markdown fences and malformed output.

    Args:
        raw: Raw text response from Claude.

    Returns:
        Parsed dict from the response.

    Raises:
        ValueError: If no valid JSON could be extracted from the response.
    """
    s = raw.strip()
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        pass

    fence = s
    if "```" in s:
        start = s.find("```")
        end = s.find("```", start + 3)
        if end != -1:
            line_end = s.find("\n", start)
            if line_end != -1 and line_end < end:
                fence = s[line_end:end].strip()
            else:
                fence = s[start + 3:end].strip()

    try:
        return json.loads(fence)
    except json.JSONDecodeError:
        pass

    brace_start = s.find("{")
    brace_end = s.rfind("}")
    if brace_start != -1 and brace_end > brace_start:
        try:
            return json.loads(s[brace_start:brace_end + 1])
        except json.JSONDecodeError:
            pass

    raise ValueError("Could not parse JSON from response")


def validate_drinks(data: dict) -> list[dict]:
    """Validate a drink response dict against the expected schema.

    Args:
        data: Parsed JSON dict from Claude's response.

    Returns:
        A list of validated drink dicts.

    Raises:
        ValueError: If the data fails any schema validation check (wrong type, missing fields,
            invalid base/served values, empty ingredient/steps lists, etc.).
    """
    if not isinstance(data, dict):
        raise ValueError("Response was not a JSON object")

    drinks = data.get("drinks")
    if not isinstance(drinks, list):
        raise ValueError("Missing 'drinks' array")
    if len(drinks) < 2 or len(drinks) > 4:
        raise ValueError("Expected 2–4 drinks")

    required = {"name", "base", "description", "ingredients", "steps", "flavour_profile", "best_served"}
    for i, d in enumerate(drinks):
        if not isinstance(d, dict):
            raise ValueError(f"Drink at index {i} is not an object")
        missing = required - set(d.keys())
        if missing:
            raise ValueError(f"Drink at index {i} missing fields: {', '.join(missing)}")
        if d.get("base") not in VALID_BASES:
            raise ValueError(f"Drink at index {i} has invalid base: {d['base']}")
        if d.get("best_served") not in VALID_SERVED:
            raise ValueError(f"Drink at index {i} has invalid best_served: {d['best_served']}")
        if not isinstance(d.get("ingredients"), list) or len(d["ingredients"]) == 0:
            raise ValueError(f"Drink at index {i} ingredients must be a non-empty list")
        for ing in d["ingredients"]:
            if not isinstance(ing, dict) or not ing.get("item") or not ing.get("amount"):
                raise ValueError(f"Drink at index {i} ingredient missing item or amount")
        if not isinstance(d.get("steps"), list) or len(d["steps"]) == 0:
            raise ValueError(f"Drink at index {i} steps must be a non-empty list")
        if not isinstance(d.get("flavour_profile"), list):
            raise ValueError(f"Drink at index {i} flavour_profile must be a list")

    return drinks

# ── Error handler for rate limits ───────────────────────────────────
@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail": "Too many requests — take a breather and try again in a minute."},
    )

# ── Routes ──────────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/drinks", response_model=DrinkResponse)
@limiter.limit("10/minute")
async def generate_drinks(req: DrinkRequest, request: Request):
    prompt = req.prompt.strip()

    sanitised = html.escape(prompt)

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": sanitised}],
        )
    except anthropic.AuthenticationError:
        logger.error("Anthropic authentication failed — check API key")
        raise HTTPException(status_code=500, detail="Service misconfigured — contact admin.")
    except anthropic.RateLimitError:
        logger.warning("Anthropic rate limit exceeded")
        raise HTTPException(status_code=429, detail="Too many requests — slow down a bit.")
    except anthropic.APIStatusError as e:
        logger.error("Anthropic API status error: %s %s", e.status_code, e.message)
        raise HTTPException(status_code=500, detail="Something went wrong — try again.")
    except Exception as e:
        logger.exception("Unexpected error calling Claude API")
        raise HTTPException(status_code=500, detail="Something went wrong — try again.")

    # Parse response
    block = response.content[0] if response.content else None
    if not block or block.type != "text":
        raise HTTPException(status_code=422, detail=CLAUDE_PARSE_ERROR)

    try:
        data = extract_json(block.text)
    except ValueError:
        logger.warning("Failed to extract JSON from Claude response")
        raise HTTPException(status_code=422, detail=CLAUDE_PARSE_ERROR)

    # Check for off-topic rejection from Claude
    if isinstance(data, dict) and "error" in data:
        raise HTTPException(status_code=400, detail=data["error"])

    # Schema validation
    try:
        validated = validate_drinks(data)
    except ValueError:
        logger.warning("Drink validation failed")
        raise HTTPException(status_code=422, detail=CLAUDE_PARSE_ERROR)

    return DrinkResponse(drinks=[Drink(**d) for d in validated])
