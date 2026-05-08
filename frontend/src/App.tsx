import { useState, useCallback } from "react";
import { DrinkCard } from "./components/DrinkCard";
import { PromptInput } from "./components/PromptInput";
import { LoadingState } from "./components/LoadingState";
import type { Drink } from "./types";

const LOADING_MESSAGES = [
  "Tamping the grounds...",
  "Steaming the milk...",
  "Whisking the matcha...",
  "Pulling a fresh shot...",
  "Dialling in the grind...",
  "Frothing something special...",
];

function randomLoadingMessage() {
  return LOADING_MESSAGES[Math.floor(Math.random() * LOADING_MESSAGES.length)];
}

export default function App() {
  const [prompt, setPrompt] = useState("");
  const [drinks, setDrinks] = useState<Drink[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = useCallback(async () => {
    if (!prompt.trim() || loading) return;

    setLoading(true);
    setError(null);
    setDrinks(null);

    try {
      const res = await fetch("/api/drinks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt: prompt.trim() }),
      });

      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.error || `Server error (${res.status})`);
      }

      const data = await res.json();

      if (!data.drinks || data.drinks.length === 0) {
        setError("Hmm, the barista drew a blank. Try a different mood or flavour!");
      } else {
        setDrinks(data.drinks);
      }
    } catch (err) {
      console.error("Drink generation failed:", err);
      if (err instanceof TypeError) {
        setError("Couldn't reach the server. Check your connection.");
      } else {
        setError((err as Error).message);
      }
    } finally {
      setLoading(false);
    }
  }, [prompt, loading]);

  const handleDismissError = () => setError(null);

  return (
    <div className="app">
      <div className="grain" />

      <header className="header">
        <div className="header-inner">
          <h1 className="logo">
            <span className="logo-mark">BREW</span>
            <span className="logo-dot" />
            <span className="logo-sub">LAB</span>
          </h1>
          <p className="header-tagline">Coffee & matcha, engineered by AI.</p>
        </div>
      </header>

      <main className="main">
        <PromptInput
          value={prompt}
          onChange={setPrompt}
          onSubmit={handleSubmit}
          disabled={loading}
        />

        {error && (
          <div className="error-banner">
            <span className="error-text">{error}</span>
            <button className="error-dismiss" onClick={handleDismissError} aria-label="Dismiss">
              ×
            </button>
          </div>
        )}

        {loading && <LoadingState message={randomLoadingMessage()} />}

        {drinks && (
          <div className="drink-grid">
            {drinks.map((drink, i) => (
              <DrinkCard key={i} drink={drink} index={i} />
            ))}
          </div>
        )}

        {!drinks && !loading && !error && (
          <div className="empty-state">
            <div className="empty-icon">☕</div>
            <p className="empty-title">What's your vibe?</p>
            <p className="empty-sub">
              Tell us your mood, flavour cravings, or what's in your kitchen.
              We'll craft something for you.
            </p>
          </div>
        )}
      </main>

      <footer className="footer">
        <p>AI-generated recipes — always use your best judgment.</p>
      </footer>
    </div>
  );
}
