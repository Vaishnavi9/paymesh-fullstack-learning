-- Fictional merchants for sorting, filtering, Page, Slice and Window lessons.
-- Run in paymesh_mapping_lab after 001_schema.sql and 002_seed.sql.
-- Deterministic keys make reruns safe: existing merchant codes are not updated.
\set ON_ERROR_STOP on

BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '30s';

DO $$
BEGIN
    IF current_database() <> 'paymesh_mapping_lab' THEN
        RAISE EXCEPTION 'This seed script is only for paymesh_mapping_lab';
    END IF;
END;
$$;

INSERT INTO paymesh_mapping.merchants
    (merchant_id, merchant_code, display_name, status, created_at)
SELECT
    ('10000000-0000-4000-8000-' || lpad(n::text, 12, '0'))::uuid,
    'LABM-' || lpad(n::text, 5, '0'),
    (ARRAY['Atlas Fitness', 'Beacon Market', 'Cedar Books', 'Delta Travel',
           'Elm Coffee', 'Falcon Sports', 'Grove Music', 'Harbor Cycles',
           'Indigo Home', 'Juniper Foods'])[((n - 1) / 5) % 10 + 1]
        || ' ' || lpad((((n - 1) / 50) + 1)::text, 3, '0'),
    CASE WHEN n % 5 = 0 THEN 'PAUSED' ELSE 'ACTIVE' END,
    TIMESTAMPTZ '2026-01-01 09:00:00+00'
        + ((n - 1) / 5) * INTERVAL '1 minute'
FROM generate_series(1, 10000) AS seed(n)
ON CONFLICT (merchant_code) DO NOTHING;

-- Verify the seed namespace before committing. A conflicting existing code
-- with a different UUID is not silently accepted or overwritten.
DO $$
BEGIN
    IF (SELECT count(*)
        FROM generate_series(1, 10000) AS seed(n)
        JOIN paymesh_mapping.merchants m
          ON m.merchant_code = 'LABM-' || lpad(n::text, 5, '0')
         AND m.merchant_id =
             ('10000000-0000-4000-8000-' || lpad(n::text, 12, '0'))::uuid) <> 10000 THEN
        RAISE EXCEPTION 'Expected all 10000 practice merchant identities';
    END IF;
END;
$$;

COMMIT;

ANALYZE paymesh_mapping.merchants;

SELECT count(*) AS total_merchants FROM paymesh_mapping.merchants;
SELECT status, count(*) AS practice_merchants
FROM paymesh_mapping.merchants
WHERE merchant_code ~ '^LABM-[0-9]{5}$'
GROUP BY status
ORDER BY status;

SELECT merchant_code, display_name, status, created_at
FROM paymesh_mapping.merchants
WHERE merchant_code BETWEEN 'LABM-00001' AND 'LABM-00006'
ORDER BY merchant_code;
