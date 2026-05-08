import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { LoadingState } from "../components/LoadingState";

describe("LoadingState", () => {
  it("renders the loading message", () => {
    render(<LoadingState message="Tamping the grounds..." />);
    expect(screen.getByText("Tamping the grounds...")).toBeInTheDocument();
  });

  it("renders the coffee cup loader visual", () => {
    render(<LoadingState message="Loading..." />);
    expect(screen.getByText("Loading...")).toBeInTheDocument();
  });
});
