-- Standalone mapping practice. Run only in paymesh_mapping_lab.

-- No existing PayMesh acceptance tables or application files are changed.

\set ON_ERROR_STOP on

BEGIN;

CREATE SCHEMA paymesh_mapping;

CREATE TABLE paymesh_mapping.merchants (
    merchant_id uuid PRIMARY KEY,
    merchant_code varchar(20) NOT NULL UNIQUE,
    display_name varchar(80) NOT NULL,
    status varchar(16) NOT NULL DEFAULT 'ACTIVE',
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK (status IN ('ACTIVE', 'PAUSED')),
    CHECK (btrim(display_name) <> '')
);

CREATE TABLE paymesh_mapping.currencies (
    currency_code varchar(3) PRIMARY KEY,
    display_name varchar(64) NOT NULL,
    minor_units smallint NOT NULL,
    CHECK (currency_code ~ '^[A-Z]{3}$'),
    CHECK (minor_units BETWEEN 0 AND 3)
);

CREATE TABLE paymesh_mapping.merchant_profiles (
    merchant_id uuid PRIMARY KEY REFERENCES paymesh_mapping.merchants(merchant_id),
    legal_name varchar(120) NOT NULL,
    country_code varchar(2) NOT NULL,
    support_email varchar(120),
    CHECK (country_code ~ '^[A-Z]{2}$')
);

CREATE TABLE paymesh_mapping.merchant_currencies (
    merchant_id uuid NOT NULL REFERENCES paymesh_mapping.merchants(merchant_id),
    currency_code varchar(3) NOT NULL REFERENCES paymesh_mapping.currencies(currency_code),
    enabled_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (merchant_id, currency_code)
);

CREATE TABLE paymesh_mapping.payments (
    payment_id uuid PRIMARY KEY,
    merchant_id uuid NOT NULL REFERENCES paymesh_mapping.merchants(merchant_id),
    currency_code varchar(3) NOT NULL REFERENCES paymesh_mapping.currencies(currency_code),
    merchant_reference varchar(80) NOT NULL,
    idempotency_key varchar(64) NOT NULL,
    request_fingerprint char(64) NOT NULL,
    amount_minor bigint NOT NULL,
    status varchar(16) NOT NULL DEFAULT 'CREATED',
    version bigint NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (merchant_id, idempotency_key),
    CHECK (idempotency_key ~ '^[A-Za-z0-9._:-]{1,64}$'),
    CHECK (request_fingerprint ~ '^[0-9a-f]{64}$'),
    CHECK (amount_minor > 0),
    CHECK (version >= 0),
    CHECK (status IN ('CREATED', 'AUTHORIZED', 'CAPTURED', 'FAILED', 'CANCELLED'))
);

CREATE TABLE paymesh_mapping.payment_attempts (
    attempt_id uuid PRIMARY KEY,
    payment_id uuid NOT NULL REFERENCES paymesh_mapping.payments(payment_id),
    attempt_no integer NOT NULL,
    provider varchar(16) NOT NULL,
    provider_reference varchar(100),
    status varchar(16) NOT NULL DEFAULT 'PENDING',
    failure_code varchar(64),
    created_at timestamptz NOT NULL DEFAULT now(),
    completed_at timestamptz,
    UNIQUE (payment_id, attempt_no),
    UNIQUE (provider, provider_reference),
    CHECK (attempt_no > 0),
    CHECK (provider IN ('STRIPE', 'ADYEN', 'PAYPAL')),
    CHECK (status IN ('PENDING', 'SUCCEEDED', 'FAILED'))
);

CREATE TABLE paymesh_mapping.refunds (
    refund_id uuid PRIMARY KEY,
    payment_id uuid NOT NULL REFERENCES paymesh_mapping.payments(payment_id),
    idempotency_key varchar(64) NOT NULL,
    amount_minor bigint NOT NULL,
    status varchar(16) NOT NULL DEFAULT 'REQUESTED',
    version bigint NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (payment_id, idempotency_key),
    CHECK (amount_minor > 0),
    CHECK (version >= 0),
    CHECK (status IN ('REQUESTED', 'SUCCEEDED', 'FAILED'))
);

CREATE TABLE paymesh_mapping.outbox_events (
    event_id uuid PRIMARY KEY,
    payment_id uuid NOT NULL REFERENCES paymesh_mapping.payments(payment_id),
    event_type varchar(80) NOT NULL,
    payload jsonb NOT NULL,
    status varchar(16) NOT NULL DEFAULT 'PENDING',
    publish_attempts integer NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL DEFAULT now(),
    published_at timestamptz,
    CHECK (jsonb_typeof(payload) = 'object'),
    CHECK (publish_attempts >= 0),
    CHECK (status IN ('PENDING', 'PUBLISHED', 'DEAD')),
    CHECK ((status = 'PUBLISHED' AND published_at IS NOT NULL) OR (status <> 'PUBLISHED' AND published_at IS NULL))
);

CREATE INDEX payments_merchant_history ON paymesh_mapping.payments (merchant_id, created_at DESC, payment_id DESC);

CREATE INDEX payments_currency ON paymesh_mapping.payments (currency_code);

CREATE INDEX merchant_currencies_currency ON paymesh_mapping.merchant_currencies (currency_code);

CREATE INDEX pending_outbox_events ON paymesh_mapping.outbox_events (created_at, event_id) WHERE status = 'PENDING';

COMMIT;
