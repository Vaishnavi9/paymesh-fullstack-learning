// Existing behavior checks for tool setup; these are not learner-written TDD tests.
import { describe, expect, it, vi } from "vitest";
import { fetchMerchants } from "../../../src/features/merchants/api/merchantApi";
import type { MerchantWindow } from "../../../src/features/merchants/types";

describe("merchant API request contract", () => {
  it("preserves a cursor containing spaces and an ampersand", async () => {
    const cursor = { displayName: "North & South Fitness", merchantId: "merchant-42" };
    const response: MerchantWindow = { items: [], hasNext: false, nextCursor: null };
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(
      new Response(JSON.stringify(response), { status: 200 }),
    );
    vi.stubGlobal("fetch", fetchMock);

    expect(await fetchMerchants("ACTIVE", cursor)).toEqual(response);
    const url = new URL(String(fetchMock.mock.calls[0][0]), "http://localhost");
    expect(url.pathname).toBe("/api/v1/merchants/scroll");
    expect(url.searchParams.get("status")).toBe("ACTIVE");
    expect(url.searchParams.get("afterName")).toBe(cursor.displayName);
    expect(url.searchParams.get("afterId")).toBe(cursor.merchantId);
  });

  it("reports a server failure instead of returning an empty list", async () => {
    vi.stubGlobal("fetch", vi.fn<typeof fetch>().mockResolvedValue(
      new Response(null, { status: 503 }),
    ));
    await expect(fetchMerchants("ACTIVE")).rejects.toThrow("Merchant request failed: 503");
  });
});
