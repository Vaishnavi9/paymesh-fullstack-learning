export type Merchnat = {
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
