// @vitest-environment jsdom

import { afterEach, expect, test } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import "@testing-library/jest-dom/vitest";
import { MerchantList } from "../../../src/features/merchants/components/MerchantList";

afterEach(cleanup);

test("displays the search term received through props", () => {
  render(<MerchantList searchTerm="Acme" />);

  expect(screen.getByText("???")).toBeInTheDocument();
});
