const CREATE_PAYMENT_URL = "/api/v1/practise/payments";

export type CreatePaymentRequest = {
  merchantId: string;
  currencyCode: string;
  merchantReference: string;
  amountMinor: number;
};

export type CreatePaymentResponse = {
  paymentId: string;
  merchantReference: string;
  amountMinor: number;
  status: string;
};

export async function createPayment(
  request: CreatePaymentRequest,
  idempotencyKey: string,
): Promise<CreatePaymentResponse> {
  const response = await fetch(CREATE_PAYMENT_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Idempotency-Key": idempotencyKey,
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    throw new Error(`Payment creation failed: ${response.status}`);
  }

  const payment: unknown = await response.json();
  if (
    typeof payment !== "object" ||
    payment === null ||
    Array.isArray(payment)
  ) {
    throw new Error("Invalid payment response.");
  }
  if (!("paymentId" in payment) || typeof payment.paymentId !== "string") {
    throw new Error("Invalid payment ID in response.");
  }
  if (
    !("merchantReference" in payment) ||
    typeof payment.merchantReference !== "string"
  ) {
    throw new Error("Invalid merchant reference in response.");
  }
  if (
    !("amountMinor" in payment) ||
    typeof payment.amountMinor !== "number" ||
    !Number.isSafeInteger(payment.amountMinor) ||
    payment.amountMinor <= 0
  ) {
    throw new Error("Invalid payment amount in response.");
  }
  if (!("status" in payment) || typeof payment.status !== "string") {
    throw new Error("Invalid payment status in response.");
  }

  return {
    paymentId: payment.paymentId,
    merchantReference: payment.merchantReference,
    amountMinor: payment.amountMinor,
    status: payment.status,
  };
}
