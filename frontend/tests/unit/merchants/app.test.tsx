// @vitest-environment jsdom

import { afterEach, expect, test } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import App from "../../../src/App";

test("shows PAUSED when App first ", () => {
  render(<App />);
  expect(
    screen.getByRole("heading", { name: "Merchant List: PAUSED" }),
  ).toBeInTheDocument();
});
