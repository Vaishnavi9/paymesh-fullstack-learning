-- Executable verification, not a mock. Test writes are rolled back.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL search_path = paymesh_mapping;
DO $$
BEGIN
 IF (SELECT count(*) FROM information_schema.tables WHERE table_schema='paymesh_mapping' AND table_type='BASE TABLE') <> 8 THEN
  RAISE EXCEPTION 'Expected eight practice tables'; END IF;
 IF (SELECT count(*) FROM payments) <> 4 THEN RAISE EXCEPTION 'Expected four seeded payments'; END IF;
 BEGIN
  INSERT INTO merchant_profiles VALUES ('00000000-0000-0000-0000-000000000009','Missing merchant','DE',NULL);
  RAISE EXCEPTION 'Missing parent was accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS: missing merchant is rejected'; END;
 BEGIN
  INSERT INTO merchant_profiles VALUES ('00000000-0000-0000-0000-000000000001','Duplicate profile','DE',NULL);
  RAISE EXCEPTION 'Second profile was accepted';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS: shared primary key limits profiles to one'; END;
 BEGIN
  INSERT INTO merchant_currencies(merchant_id,currency_code) VALUES ('00000000-0000-0000-0000-000000000001','EUR');
  RAISE EXCEPTION 'Repeated merchant-currency pair was accepted';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS: composite key rejects duplicate link'; END;
 BEGIN
  UPDATE payments SET currency_code='ZZZ' WHERE merchant_reference='P42';
  RAISE EXCEPTION 'Unknown currency was accepted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS: unknown currency is rejected'; END;
 BEGIN
  UPDATE payments SET amount_minor=0 WHERE merchant_reference='P42';
  RAISE EXCEPTION 'Zero amount was accepted';
 EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS: positive amount check is enforced'; END;
 BEGIN
  UPDATE payments SET idempotency_key='request-1' WHERE merchant_reference='P43';
  RAISE EXCEPTION 'Merchant-scoped duplicate was accepted';
 EXCEPTION WHEN unique_violation THEN RAISE NOTICE 'PASS: same merchant cannot reuse a key for another row'; END;
 IF (SELECT count(*) FROM payments WHERE idempotency_key='request-1') <> 2 THEN
  RAISE EXCEPTION 'Distinct merchants should be able to share the same key text'; END IF;
 RAISE NOTICE 'PASS: distinct merchants can use the same key text';
 BEGIN
  DELETE FROM merchants WHERE merchant_code='M1';
  RAISE EXCEPTION 'Referenced parent was deleted';
 EXCEPTION WHEN foreign_key_violation THEN RAISE NOTICE 'PASS: referenced merchant cannot be deleted'; END;
 -- This deliberately demonstrates an unimplemented cross-row business guarantee.
 INSERT INTO refunds(refund_id,payment_id,idempotency_key,amount_minor,status)
 VALUES ('00000000-0000-0000-0000-000000000999','00000000-0000-0000-0000-000000000042','over-refund-demo',10000,'REQUESTED');
 RAISE NOTICE 'LIMITATION VERIFIED: FK/checks alone permit over-refunding; this test is rolled back';
END $$;
ROLLBACK;

-- A deliberate rollback after two writes demonstrates the database boundary only.
BEGIN;
INSERT INTO paymesh_mapping.payments(payment_id,merchant_id,currency_code,merchant_reference,idempotency_key,request_fingerprint,amount_minor)
VALUES ('00000000-0000-0000-0000-000000000900','00000000-0000-0000-0000-000000000001','EUR','P900','rollback-demo',repeat('f',64),500);
INSERT INTO paymesh_mapping.outbox_events(event_id,payment_id,event_type,payload)
VALUES ('00000000-0000-0000-0000-000000000900','00000000-0000-0000-0000-000000000900','PaymentCreated','{}');
ROLLBACK;
DO $$
BEGIN
 IF EXISTS(SELECT 1 FROM paymesh_mapping.payments WHERE merchant_reference='P900')
 OR EXISTS(SELECT 1 FROM paymesh_mapping.outbox_events WHERE event_id='00000000-0000-0000-0000-000000000900')
 THEN RAISE EXCEPTION 'Rollback did not remove both inserts'; END IF;
 RAISE NOTICE 'PASS: transaction rollback removes both payment and outbox insert';
 IF EXISTS(SELECT 1 FROM paymesh_mapping.refunds WHERE idempotency_key='over-refund-demo')
 THEN RAISE EXCEPTION 'Verification data leaked'; END IF;
END $$;
SELECT 'merchants' AS table_name,count(*) AS rows FROM paymesh_mapping.merchants
UNION ALL SELECT 'currencies',count(*) FROM paymesh_mapping.currencies
UNION ALL SELECT 'merchant_profiles',count(*) FROM paymesh_mapping.merchant_profiles
UNION ALL SELECT 'merchant_currencies',count(*) FROM paymesh_mapping.merchant_currencies
UNION ALL SELECT 'payments',count(*) FROM paymesh_mapping.payments
UNION ALL SELECT 'payment_attempts',count(*) FROM paymesh_mapping.payment_attempts
UNION ALL SELECT 'refunds',count(*) FROM paymesh_mapping.refunds
UNION ALL SELECT 'outbox_events',count(*) FROM paymesh_mapping.outbox_events ORDER BY table_name;
