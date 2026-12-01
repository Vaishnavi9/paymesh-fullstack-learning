import type { Merchant, MerchantStatus, MerchantPage } from "../types";

export async function fetchMerchantPage(
  status: MerchantStatus,
  page: number,
  size: number,
) {
  const params = new URLSearchParams({
    status,
    page: String(page),
    size: String(size),
  });

  const response = await fetch(`/api/v1/merchants?${params}`);

  if (!response.ok) {
    throw new Error(`Merchant request failed: ${response.status}`);
  }

  const data: unknown = await response.json();

  if (
    typeof data !== "object" ||
    data === null ||
    Array.isArray(data) ||
    !("content" in data) ||
    !Array.isArray(data.content)
  ) {
    throw new Error("Invalid merchant page response.");
  }

  return data as MerchantPage;
}

function isMerchant(value: unknown): value is Merchant {
  return (
    typeof value === "object" &&
    value !== null &&
    "merchantId" in value &&
    typeof value.merchantId === "string" &&
    "merchantCode" in value &&
    typeof value.merchantCode === "string" &&
    "displayName" in value &&
    typeof value.displayName === "string" &&
    "status" in value &&
    typeof value.status === "string" &&
    "createdAt" in value &&
    typeof value.createdAt === "string"
  );
}
