package com.practice.cashflow.adapter.in.web;

import java.util.List;
import java.util.UUID;

public record MerchantWindowResponse(
        List<MerchantResponse> items,
        boolean hasNext,
        Cursor nextCursor
) {
    public record Cursor (
            String displayName,
            UUID merchantId)
    { }
}
