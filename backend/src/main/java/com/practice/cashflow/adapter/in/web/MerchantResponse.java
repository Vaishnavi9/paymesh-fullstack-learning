package com.practice.cashflow.adapter.in.web;

import java.time.Instant;
import java.util.UUID;

public record MerchantResponse(
        UUID merchantId,
        String merchantCode,
        String displayName,
        String status,
        Instant createdAt
) {
}
