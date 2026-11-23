import type { MerchantWindow } from "../api/types";

const MERCHANT_SCROLL_URL = "/api/merchants/scroll";

export async function fetchMerchants(status: string): Promise<MerchantWindow> {
  const params = new URLSearchParams({ status });
  const response = await fetch(`${MERCHANT_SCROLL_URL}?${params.toString()}`);

  if (!response.ok) {
    throw new Error(`Merchant request failed: ${response.status}`);
  }
  const data = await response.json();
  return data;
}
