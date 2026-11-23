-- Fictional teaching rows. UUID suffixes match the labels used in the diagrams.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL search_path = paymesh_mapping;

INSERT INTO currencies VALUES ('EUR','Euro',2), ('USD','US Dollar',2), ('JPY','Japanese Yen',0);
INSERT INTO merchants(merchant_id,merchant_code,display_name,status,created_at) VALUES
 ('00000000-0000-0000-0000-000000000001','M1','North Fitness','ACTIVE','2026-11-20T09:00:00Z'),
 ('00000000-0000-0000-0000-000000000002','M2','South Fitness','ACTIVE','2026-11-20T09:00:00Z');
INSERT INTO merchant_profiles VALUES
 ('00000000-0000-0000-0000-000000000001','North Fitness Demo GmbH','DE','support@north-fitness.example');
INSERT INTO merchant_currencies(merchant_id,currency_code,enabled_at) VALUES
 ('00000000-0000-0000-0000-000000000001','EUR','2026-11-20T09:00:00Z'),
 ('00000000-0000-0000-0000-000000000001','USD','2026-11-20T09:00:00Z'),
 ('00000000-0000-0000-0000-000000000002','EUR','2026-11-20T09:00:00Z'),
 ('00000000-0000-0000-0000-000000000002','JPY','2026-11-20T09:00:00Z');
-- Fingerprints here are placeholders, not an implementation of canonical request hashing.
INSERT INTO payments(payment_id,merchant_id,currency_code,merchant_reference,idempotency_key,request_fingerprint,amount_minor,status,created_at,updated_at) VALUES
 ('00000000-0000-0000-0000-000000000042','00000000-0000-0000-0000-000000000001','EUR','P42','request-1',repeat('a',64),1000,'CAPTURED','2026-11-20T10:00:00Z','2026-11-20T10:01:00Z'),
 ('00000000-0000-0000-0000-000000000043','00000000-0000-0000-0000-000000000001','EUR','P43','request-2',repeat('b',64),700,'CREATED','2026-11-20T10:02:00Z','2026-11-20T10:02:00Z'),
 ('00000000-0000-0000-0000-000000000044','00000000-0000-0000-0000-000000000002','JPY','P44','request-1',repeat('c',64),2500,'AUTHORIZED','2026-11-20T10:03:00Z','2026-11-20T10:03:00Z'),
 ('00000000-0000-0000-0000-000000000045','00000000-0000-0000-0000-000000000002','EUR','P45','request-2',repeat('d',64),2000,'FAILED','2026-11-20T10:04:00Z','2026-11-20T10:04:00Z');
INSERT INTO payment_attempts(attempt_id,payment_id,attempt_no,provider,provider_reference,status,failure_code,created_at,completed_at) VALUES
 ('00000000-0000-0000-0000-000000000101','00000000-0000-0000-0000-000000000042',1,'STRIPE','demo-provider-101','FAILED','DECLINED','2026-11-20T10:00:00Z','2026-11-20T10:00:10Z'),
 ('00000000-0000-0000-0000-000000000102','00000000-0000-0000-0000-000000000042',2,'STRIPE','demo-provider-102','SUCCEEDED',NULL,'2026-11-20T10:00:30Z','2026-11-20T10:01:00Z'),
 ('00000000-0000-0000-0000-000000000103','00000000-0000-0000-0000-000000000044',1,'ADYEN','demo-provider-103','SUCCEEDED',NULL,'2026-11-20T10:03:00Z','2026-11-20T10:03:10Z'),
 ('00000000-0000-0000-0000-000000000104','00000000-0000-0000-0000-000000000045',1,'PAYPAL','demo-provider-104','FAILED','DECLINED','2026-11-20T10:04:00Z','2026-11-20T10:04:10Z');
INSERT INTO refunds(refund_id,payment_id,idempotency_key,amount_minor,status,created_at) VALUES
 ('00000000-0000-0000-0000-000000000201','00000000-0000-0000-0000-000000000042','refund-1',300,'SUCCEEDED','2026-11-20T11:00:00Z'),
 ('00000000-0000-0000-0000-000000000202','00000000-0000-0000-0000-000000000042','refund-2',200,'REQUESTED','2026-11-20T11:02:00Z');
INSERT INTO outbox_events(event_id,payment_id,event_type,payload,created_at)
SELECT ('00000000-0000-0000-0000-' || lpad((300+row_number() OVER (ORDER BY payment_id))::text,12,'0'))::uuid,
 payment_id, 'Payment' || initcap(lower(status)),
 jsonb_build_object('paymentId',payment_id,'status',status,'amountMinor',amount_minor,'currency',currency_code),
 updated_at FROM payments;
COMMIT;
