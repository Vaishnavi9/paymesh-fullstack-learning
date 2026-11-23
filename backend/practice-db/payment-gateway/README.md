# Payment gateway mapping practice

Created on 20 November 2026. This is a new teaching model, not an inferred requirement of PayMesh or a production-ready gateway. Java source, Maven configuration, old acceptance SQL, shipment data and MongoDB data were not changed.

## Where the tables are

- Host: `127.0.0.1`, port `25432`.
- Database: `paymesh_mapping_lab`.
- Schema: `paymesh_mapping`.
- Local container: `spring-shipment-practice-postgres-1` (PostgreSQL 17).
- Use the existing local PostgreSQL login. No password is included in the shareable files.
- The restored application is not connected to this database yet. It still uses JDBC; JPA dependencies and entities remain learner work.

## Reproduce in a fresh, empty practice database

Run `001_schema.sql`, then `002_seed.sql`, then `003_verify.sql`, with psql and ON_ERROR_STOP enabled. The schema script deliberately fails if the schema already exists; it does not drop or overwrite anything. Files contain psql commands such as `\set`; for a GUI SQL editor, execute the SQL statements without the psql meta-command lines.

`001_schema.sql` is generated from `diagrams/schema-mapping/gateway_model.py`; edit that model and regenerate both SQL and diagrams together. Regeneration only changes files, not the running database. Existing databases need an explicit migration.

## The tables and seeded rows

| Table | Rows | Meaning |
|---|---:|---|
| merchants | 2 | M1 North Fitness; M2 South Fitness |
| currencies | 3 | EUR, USD, JPY; minor units are 2, 2, 0 |
| merchant_profiles | 1 | M1 has a profile; M2 does not |
| merchant_currencies | 4 | M1 supports EUR/USD; M2 supports EUR/JPY |
| payments | 4 | P42 EUR 10 captured; P43 EUR 7 created; P44 JPY 2500 authorized; P45 EUR 20 failed |
| payment_attempts | 4 | P42 has two attempts, P43 none, P44/P45 one each |
| refunds | 2 | P42 has EUR 3 succeeded and EUR 2 requested |
| outbox_events | 4 | Four pending fictional events; nothing is published |

P42–P45 are readable `merchant_reference` values. The payment primary keys are UUIDs ending 042–045. M1/M2 are merchant codes; merchant primary keys are UUIDs ending 001/002. Fingerprints are explicit placeholders for this data set, not a hashing algorithm.

## Larger merchant query dataset

`004_seed_merchants_10000.sql` adds 10,000 fictional merchants with codes
`LABM-00001` through `LABM-10000`. It leaves the original M1/M2 rows intact.
Run it explicitly in `paymesh_mapping_lab`; it is not applied by Spring Boot.
Existing merchant codes are skipped rather than overwritten on a rerun.

On the initial load, the new rows comprise 8,000 ACTIVE and 2,000 PAUSED
merchants. Each group of five shares a display name and creation timestamp,
providing ties for sorting and pagination exercises. Use the unique
`merchantId` or `merchantCode` as a final ordering field. There are 2,000
distinct practice display names and 2,000 distinct practice timestamps.
The full table initially contains 10,002 merchants including M1/M2.
These additional merchants have no payments or profiles; later join lessons
can show the difference between inner and left joins. This script changes
only the merchant rows and refreshes PostgreSQL's table statistics.

The existing Java `Merchant` entity maps this table. The merchant repository,
service, endpoint, and application connection remain learning steps.

## What was actually verified

The verification SQL ran successfully against PostgreSQL 17. It checks missing-parent rejection, one profile per merchant, unique merchant/currency pairs, unknown currency rejection, positive amounts, merchant-scoped idempotency-key uniqueness, shared key text across merchants, and prevention of deleting referenced merchants. A payment and outbox insert were rolled back together and checked to be absent. Verification writes are rolled back.

## Guarantees still to implement

- Idempotency: uniqueness prevents duplicate payment rows; returning the old response and comparing canonical fingerprints need application logic. The schema alone does not prevent duplicate provider calls.
- Status checks restrict labels, not transitions or the relationship between payment and attempt state.
- Refund totals: a deliberately oversized refund was accepted in a rolled-back test. Serialize the check and reservation for a payment; count in-flight refunds according to an explicit contract.
- `version` does nothing automatically for JDBC. A later JPA `@Version` mapping or conditional SQL update must use and increment it.
- `updated_at DEFAULT now()` initializes an omitted value on INSERT. It does not update itself on UPDATE.
- The merchant/currency link describes availability. Payment FKs validate merchant and currency independently, not that their pair exists in this link. If that becomes a strict requirement, add a composite FK or a carefully coordinated business rule. Do not claim it is already enforced.
- Foreign keys use the default NO ACTION deletion behavior, with no cascading deletion of history.
- Refund currency is inherited from its payment. Once processing begins, changing payment amount/currency must be controlled in the application or an explicit database policy.
- The outbox does not publish by itself. Relay claiming, backoff, failure monitoring and consumer deduplication are separate lessons. Saving a payment and event must use the same transaction.
- This model omits settlement accounting, reconciliation, disputes, provider credentials and sensitive payment details. It is for mapping and query practice.
- MongoDB is only a proposed read-view diagram. No collection, automatic join, replication or dual-write consistency has been implemented.

## Why amount is not another table

An amount is a value belonging to a payment/refund. Store the integer minor-unit amount with its currency context. A Java `@Embeddable` Money value object can group fields without creating a new table. Currency is a separate lookup because many payments share the same reference data. No floating-point amount or exchange-rate conversion is used here.

## References

- [PostgreSQL 17 constraints](https://www.postgresql.org/docs/17/ddl-constraints.html): PK, FK, unique, check and cross-row limitations.
- [Jakarta Persistence API](https://jakarta.ee/specifications/persistence/3.2/apidocs/jakarta.persistence/jakarta/persistence/package-summary.html): mapping annotations; use the version resolved by the eventual JPA dependency.
- [Spring Data MongoDB mapping](https://docs.spring.io/spring-data/mongodb/reference/mongodb/mapping/mapping.html): document mapping is a separate model.
