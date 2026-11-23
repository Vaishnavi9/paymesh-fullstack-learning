package com.practice.cashflow.adapter.in.web;

import com.practice.cashflow.adapter.out.persistence.MerchantStatus;
import jakarta.validation.constraints.AssertTrue;
import jakarta.validation.constraints.Size;

public record MerchantSearchRequest (
        MerchantStatus status,

        @Size(max=80, message = "name must not exceed 80 characters")
        String name
) {
    @AssertTrue(
            message="name must contain at least one non-whitespace character."
    )
    public boolean isNameValid() {
        return name == null || !name.isBlank();
    }
}
