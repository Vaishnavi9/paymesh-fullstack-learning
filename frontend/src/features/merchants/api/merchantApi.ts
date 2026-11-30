import type { MerchantStatus, MerchantWindow } from "../types";

const MERCHANT_SCROLL_URL = "/api/v1/merchants/scroll";

function buildMerchantUrl(
  status: MerchantStatus,
  cursor: MerchantWindow["nextCursor"] = null,
): string {
  const params = new URLSearchParams({ status });

  if (cursor != null) {
    params.set("afterName", cursor.displayName);
    params.set("afterId", cursor.merchantId);
  }
  return `${MERCHANT_SCROLL_URL}?${params}`;
}

export async function fetchMerchants(
  status: MerchantStatus,
  cursor: MerchantWindow["nextCursor"] = null,
): Promise<MerchantWindow> {
  const url = buildMerchantUrl(status, cursor);
  const response = await fetch(url);

  if (!response.ok) {
    throw Error(`Merchant request failed: ${response.status}`);
  }
  const data = response.json();
  return data;
}
