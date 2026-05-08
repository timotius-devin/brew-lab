import { useState, KeyboardEvent } from "react";

interface PromptInputProps {
  value: string;
  onChange: (v: string) => void;
  onSubmit: () => void;
  disabled: boolean;
}

export function PromptInput({ value, onChange, onSubmit, disabled }: PromptInputProps) {
  const [focused, setFocused] = useState(false);

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      onSubmit();
    }
  };

  return (
    <div className={`prompt-area ${focused ? "focused" : ""}`}>
      <input
        className="prompt-input"
        type="text"
        placeholder="I'm tired and want something sweet and iced..."
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
        onFocus={() => setFocused(true)}
        onBlur={() => setFocused(false)}
        disabled={disabled}
        maxLength={300}
      />
      <button
        className="prompt-btn"
        onClick={onSubmit}
        disabled={disabled || !value.trim()}
      >
        Brew it
      </button>
      <span className="char-count">{value.length}/300</span>
    </div>
  );
}
