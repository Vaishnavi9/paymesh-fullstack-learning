export type Merchant = {
  merchantId: string;
  merchantCode: string;
  displayName: string;
  status: string;
  createdAt: string;
};

export type MerchantWindow = {
  items: Merchant[];
  hasNext: boolean;
  nextCursor: {
    displayName: string;
    merchantId: string;
  } | null;
};

export type MerchantStatus = "ACTIVE" | "PAUSED";

export type MerchantPage = {
  content: Merchant[];
  number: number;
  size: number;
  totalElements: number;
  totalPages: number;
  first: boolean;
  last: boolean;
};
