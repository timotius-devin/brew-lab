import { useState } from "react";
import type { Drink } from "../types";

interface DrinkCardProps {
  drink: Drink;
  index: number;
}

export function DrinkCard({ drink, index }: DrinkCardProps) {
  const [expanded, setExpanded] = useState(false);

  const baseClass = drink.base === "matcha" ? "matcha" : "coffee";
  const servedIcon = drink.best_served === "hot" ? "♨" : drink.best_served === "iced" ? "❄" : "♨ ❄";

  return (
    <div
      className="drink-card"
      style={{ animationDelay: `${index * 0.08}s` }}
    >
      <div className={`drink-header ${baseClass}`}>
        <div className="drink-top">
          <span className={`base-badge ${baseClass}`}>{drink.base}</span>
          <span className="served-badge">{servedIcon} {drink.best_served}</span>
        </div>
        <h2 className="drink-name">{drink.name}</h2>
        <p className="drink-desc">{drink.description}</p>
      </div>

      <div className="drink-body">
        <div className="flavour-tags">
          {drink.flavour_profile.map((f, i) => (
            <span key={i} className={`flavour-tag ${baseClass}`}>{f}</span>
          ))}
        </div>

        <div className="ingredients-section">
          <h3>Ingredients</h3>
          <ul className="ingredient-list">
            {drink.ingredients.map((ing, i) => (
              <li key={i}>
                <span className="ing-amount">{ing.amount}</span>
                <span className="ing-item">{ing.item}</span>
              </li>
            ))}
          </ul>
        </div>

        <button
          className="steps-toggle"
          onClick={() => setExpanded(!expanded)}
        >
          {expanded ? "Hide steps" : "Show steps"}
          <span className={`chevron ${expanded ? "open" : ""}`}>▾</span>
        </button>

        {expanded && (
          <div className="steps-section">
            <ol className="step-list">
              {drink.steps.map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ol>
          </div>
        )}
      </div>
    </div>
  );
}
