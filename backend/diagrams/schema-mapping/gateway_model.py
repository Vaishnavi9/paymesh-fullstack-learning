"""Teaching model: emits PostgreSQL DDL and diagram metadata, no application code."""
from pathlib import Path
import json

ROOT = Path(__file__).parent
DB = ROOT.parents[1] / 'practice-db' / 'payment-gateway'

def col(name, sql, java, role=''):
    return dict(name=name, sql=sql, java=java, role=role)

TABLES = [
dict(name='merchants', title='Who accepts the payment?', fields=[
 col('merchant_id','uuid PRIMARY KEY','UUID merchantId','PK'),
 col('merchant_code','varchar(20) NOT NULL UNIQUE','String merchantCode','UQ'),
 col('display_name','varchar(80) NOT NULL','String displayName'),
 col('status',"varchar(16) NOT NULL DEFAULT 'ACTIVE'",'MerchantStatus status'),
 col('created_at','timestamptz NOT NULL DEFAULT now()','Instant createdAt'),
], checks=["CHECK (status IN ('ACTIVE', 'PAUSED'))", "CHECK (btrim(display_name) <> '')"],
 notes=['One merchant can own many payments.', 'merchant_code is a readable unique business identifier.', 'Mapping: @Entity, @Table, @Id, @Column, @Enumerated(STRING).']),
dict(name='currencies', title='A small reference / lookup table', fields=[
 col('currency_code','varchar(3) PRIMARY KEY','String currencyCode','PK'),
 col('display_name','varchar(64) NOT NULL','String displayName'),
 col('minor_units','smallint NOT NULL','short minorUnits'),
], checks=["CHECK (currency_code ~ '^[A-Z]{3}$')", 'CHECK (minor_units BETWEEN 0 AND 3)'],
 notes=['EUR: 2 minor units; 1000 means EUR 10.00. JPY: 0; 1000 means JPY 1000.', 'These rows are curated reference data; minor_units is not a conversion rate.', 'Mapping: @Entity with a String @Id. No generated identifier is needed.']),
dict(name='merchant_profiles', title='Optional one-to-one details', fields=[
 col('merchant_id','uuid PRIMARY KEY REFERENCES paymesh_mapping.merchants(merchant_id)','Merchant merchant','PK / FK'),
 col('legal_name','varchar(120) NOT NULL','String legalName'),
 col('country_code','varchar(2) NOT NULL','String countryCode'),
 col('support_email','varchar(120)','String supportEmail','NULL'),
], checks=["CHECK (country_code ~ '^[A-Z]{2}$')"],
 notes=['The primary key is also a foreign key: at most one profile per merchant.', 'A merchant may have no profile; every profile must have one merchant.', 'Mapping later: @OneToOne + @MapsId. This split is a teaching choice.']),
dict(name='merchant_currencies', title='Many-to-many through an explicit link', fields=[
 col('merchant_id','uuid NOT NULL REFERENCES paymesh_mapping.merchants(merchant_id)','Merchant merchant','PK / FK'),
 col('currency_code','varchar(3) NOT NULL REFERENCES paymesh_mapping.currencies(currency_code)','Currency currency','PK / FK'),
 col('enabled_at','timestamptz NOT NULL DEFAULT now()','Instant enabledAt'),
], checks=['PRIMARY KEY (merchant_id, currency_code)'],
 notes=['The pair is unique; merchant_id alone and currency_code alone can repeat.', 'enabled_at belongs to the relationship, so use a link entity.', 'Mapping later: @EmbeddedId + two @MapsId / @ManyToOne associations.']),
dict(name='payments', title='One payment request and its current state', fields=[
 col('payment_id','uuid PRIMARY KEY','UUID paymentId','PK'),
 col('merchant_id','uuid NOT NULL REFERENCES paymesh_mapping.merchants(merchant_id)','Merchant merchant','FK'),
 col('currency_code','varchar(3) NOT NULL REFERENCES paymesh_mapping.currencies(currency_code)','Currency currency','FK'),
 col('merchant_reference','varchar(80) NOT NULL','String merchantReference'),
 col('idempotency_key','varchar(64) NOT NULL','String idempotencyKey'),
 col('request_fingerprint','char(64) NOT NULL','String requestFingerprint'),
 col('amount_minor','bigint NOT NULL','long amountMinor'),
 col('status',"varchar(16) NOT NULL DEFAULT 'CREATED'",'PaymentStatus status'),
 col('version','bigint NOT NULL DEFAULT 0','long version'),
 col('created_at','timestamptz NOT NULL DEFAULT now()','Instant createdAt'),
 col('updated_at','timestamptz NOT NULL DEFAULT now()','Instant updatedAt'),
], checks=[
 'UNIQUE (merchant_id, idempotency_key)',
 "CHECK (idempotency_key ~ '^[A-Za-z0-9._:-]{1,64}$')",
 "CHECK (request_fingerprint ~ '^[0-9a-f]{64}$')", 'CHECK (amount_minor > 0)', 'CHECK (version >= 0)',
 "CHECK (status IN ('CREATED', 'AUTHORIZED', 'CAPTURED', 'FAILED', 'CANCELLED'))"],
 notes=['amount_minor is a value on the payment, not a separate entity/table.', 'UUIDs are supplied by the caller. version is reserved for a later @Version lesson.', 'Unique key prevents duplicate rows; replay and fingerprint comparison need application logic.']),
dict(name='payment_attempts', title='One provider call, not another payment', fields=[
 col('attempt_id','uuid PRIMARY KEY','UUID attemptId','PK'),
 col('payment_id','uuid NOT NULL REFERENCES paymesh_mapping.payments(payment_id)','Payment payment','FK'),
 col('attempt_no','integer NOT NULL','int attemptNo'),
 col('provider','varchar(16) NOT NULL','Provider provider'),
 col('provider_reference','varchar(100)','String providerReference','NULL'),
 col('status',"varchar(16) NOT NULL DEFAULT 'PENDING'",'AttemptStatus status'),
 col('failure_code','varchar(64)','String failureCode','NULL'),
 col('created_at','timestamptz NOT NULL DEFAULT now()','Instant createdAt'),
 col('completed_at','timestamptz','Instant completedAt','NULL'),
], checks=['UNIQUE (payment_id, attempt_no)', 'UNIQUE (provider, provider_reference)',
 'CHECK (attempt_no > 0)', "CHECK (provider IN ('STRIPE', 'ADYEN', 'PAYPAL'))",
 "CHECK (status IN ('PENDING', 'SUCCEEDED', 'FAILED'))"],
 notes=['One payment may have zero or many attempts; each attempt has exactly one payment.', 'Provider references are scoped by provider; multiple null references are allowed.', 'Mapping: @ManyToOne on this table. Optional @OneToMany(mappedBy="payment") on Payment.']),
dict(name='refunds', title='A separate operation against a payment', fields=[
 col('refund_id','uuid PRIMARY KEY','UUID refundId','PK'),
 col('payment_id','uuid NOT NULL REFERENCES paymesh_mapping.payments(payment_id)','Payment payment','FK'),
 col('idempotency_key','varchar(64) NOT NULL','String idempotencyKey'),
 col('amount_minor','bigint NOT NULL','long amountMinor'),
 col('status',"varchar(16) NOT NULL DEFAULT 'REQUESTED'",'RefundStatus status'),
 col('version','bigint NOT NULL DEFAULT 0','long version'),
 col('created_at','timestamptz NOT NULL DEFAULT now()','Instant createdAt'),
], checks=['UNIQUE (payment_id, idempotency_key)', 'CHECK (amount_minor > 0)', 'CHECK (version >= 0)',
 "CHECK (status IN ('REQUESTED', 'SUCCEEDED', 'FAILED'))"],
 notes=['Refund currency is inherited through payment_id; there is no second currency column.', 'A foreign key does NOT stop the total refunded amount exceeding the payment.', 'Later lesson: serialize checks and refund reservations for a payment in one transaction.']),
dict(name='outbox_events', title='A durable event waiting for delivery', fields=[
 col('event_id','uuid PRIMARY KEY','UUID eventId','PK'),
 col('payment_id','uuid NOT NULL REFERENCES paymesh_mapping.payments(payment_id)','Payment payment','FK'),
 col('event_type','varchar(80) NOT NULL','String eventType'),
 col('payload','jsonb NOT NULL','JSON mapping decided later'),
 col('status',"varchar(16) NOT NULL DEFAULT 'PENDING'",'OutboxStatus status'),
 col('publish_attempts','integer NOT NULL DEFAULT 0','int publishAttempts'),
 col('created_at','timestamptz NOT NULL DEFAULT now()','Instant createdAt'),
 col('published_at','timestamptz','Instant publishedAt','NULL'),
], checks=["CHECK (jsonb_typeof(payload) = 'object')", 'CHECK (publish_attempts >= 0)',
 "CHECK (status IN ('PENDING', 'PUBLISHED', 'DEAD'))",
 "CHECK ((status = 'PUBLISHED' AND published_at IS NOT NULL) OR (status <> 'PUBLISHED' AND published_at IS NULL))"],
 notes=['Save the payment change and event in one database transaction in a later lesson.', 'The same event_type can occur again. event_id identifies this occurrence.', 'A relay can publish twice after a crash; consumers still need idempotency.']),
]

INDEXES = [
 'CREATE INDEX payments_merchant_history ON paymesh_mapping.payments (merchant_id, created_at DESC, payment_id DESC);',
 'CREATE INDEX payments_currency ON paymesh_mapping.payments (currency_code);',
 'CREATE INDEX merchant_currencies_currency ON paymesh_mapping.merchant_currencies (currency_code);',
 "CREATE INDEX pending_outbox_events ON paymesh_mapping.outbox_events (created_at, event_id) WHERE status = 'PENDING';",
]

def write_schema():
 DB.mkdir(parents=True,exist_ok=True)
 sql=['-- Standalone mapping practice. Run only in paymesh_mapping_lab.',
      '-- No existing PayMesh acceptance tables or application files are changed.',
      '\\set ON_ERROR_STOP on', 'BEGIN;', 'CREATE SCHEMA paymesh_mapping;']
 for t in TABLES:
  parts=[f"    {c['name']} {c['sql']}" for c in t['fields']]+['    '+c for c in t['checks']]
  sql.append('CREATE TABLE paymesh_mapping.'+t['name']+' (\n'+',\n'.join(parts)+'\n);')
 sql+=INDEXES+['COMMIT;']
 (DB/'001_schema.sql').write_text('\n\n'.join(sql)+'\n')
 (ROOT/'model.json').write_text(json.dumps(TABLES,indent=2)+'\n')

if __name__=='__main__':
 write_schema()
