package com.practice.cashflow.adapter.out.persistence;

import jakarta.persistence.*;

import java.time.Instant;
import java.util.Objects;
import java.util.UUID;

@Entity
@Table(name="merchants", schema="paymesh_mapping")
public class Merchant {

    @Id
    @Column(name="merchant_id", nullable = false, updatable = false)
    private UUID merchantId;

    @Column(name="merchant_code", nullable = false, unique = true, length=20)
    private String merchantCode;

    @Column(name="display_name", nullable = false, length = 80)
    private String displayName;

    @Enumerated(EnumType.STRING)
    @Column(name="status", nullable = false, length = 16)
    private MerchantStatus status;

    @Column(name="created_at", nullable = false, updatable = false)
    private Instant createdAt;

    protected Merchant() {}

    public Merchant(
            UUID merchantId,
            String merchantCode,
            String displayName,
            Instant createdAt
    ) {
        this.merchantId = Objects.requireNonNull(merchantId);
        this.merchantCode = Objects.requireNonNull(merchantCode);
        this.displayName = Objects.requireNonNull(displayName);
        this.createdAt = Objects.requireNonNull(createdAt);
        this.status = MerchantStatus.ACTIVE;
    }

    public UUID getMerchantId() {
        return merchantId;
    }

    public String getMerchantCode() {
        return merchantCode;
    }

    public String getDisplayName() {
        return displayName;
    }

    public MerchantStatus getStatus() {
        return status;
    }

    public Instant getCreatedAt() {
        return createdAt;
    }
}
