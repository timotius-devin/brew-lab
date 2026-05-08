import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { PromptInput } from "../components/PromptInput";

describe("PromptInput", () => {
  it("renders the input and button", () => {
    render(
      <PromptInput
        value=""
        onChange={() => {}}
        onSubmit={() => {}}
        disabled={false}
      />
    );
    expect(screen.getByPlaceholderText(/tired/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /brew it/i })).toBeInTheDocument();
  });

  it("disables the button when input is empty", () => {
    render(
      <PromptInput
        value=""
        onChange={() => {}}
        onSubmit={() => {}}
        disabled={false}
      />
    );
    expect(screen.getByRole("button", { name: /brew it/i })).toBeDisabled();
  });

  it("enables the button when input has text", () => {
    render(
      <PromptInput
        value="I want something sweet"
        onChange={() => {}}
        onSubmit={() => {}}
        disabled={false}
      />
    );
    expect(screen.getByRole("button", { name: /brew it/i })).not.toBeDisabled();
  });

  it("shows character count", () => {
    render(
      <PromptInput
        value="hello"
        onChange={() => {}}
        onSubmit={() => {}}
        disabled={false}
      />
    );
    expect(screen.getByText("5/300")).toBeInTheDocument();
  });
});
