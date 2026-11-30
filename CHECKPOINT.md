# Learning checkpoint — 30 November 2026

This publication preserves the learner's current frontend application code and exercise files. It does not silently complete or repair those exercises. The backend source is unchanged by this frontend checkpoint.

## Implemented

- App owns the selected ACTIVE/PAUSED status and passes it to MerchantList.
- The API helper builds /api/v1/merchants/scroll requests with URLSearchParams, reports unsuccessful HTTP statuses, and returns parsed JSON. Its optional cursor becomes afterName and afterId.
- MerchantList stores merchants, loading, error, successful-load and manual reload state. An effect reacts to the status or reload-counter changing.
- MerchantTable receives the array through props and renders keyed rows with the existing CSS. Container scrolling displays already-loaded rows.
- Plain JavaScript/TypeScript and HTML practice files, Vitest configuration, and existing test exercises are included.

## Observed in the learning session

The learner reported these observations while running the existing local app:

- A merchant request returned HTTP 200 and a merchant array.
- DevTools Offline produced the friendly error message. Returning online and retrying cleared the error and loaded merchants again.
- Changing the selected status caused a new request while the reload counter stayed unchanged. Clicking Load merchants incremented that counter.
- Console output showed Before request, Effect continues, then Response received. The inner async loader suspended at await while the effect callback continued.
- The previous effect's cleanup log appeared before the next effect setup.

These are learner-reported manual observations, not newly executed automated tests or a fresh-checkout end-to-end verification by the publishing process.

## Work remaining

1. Cleanup only logs. Rapid status changes can allow an older response to overwrite a newer selection. Guarding stale updates and cancellation remain learning tasks, including error and loading updates.
2. The screen replaces its current batch. It does not yet store or pass the next cursor, append subsequent batches, or trigger requests from scrolling.
3. Promise<MerchantWindow> describes the expected result but does not validate the JSON at runtime. Response validation is unfinished.
4. Old rows remain visible while another status loads or when a request fails. Stale-data and empty-state behavior need further review.
5. Component test exercises are stale: app.test.tsx expects a heading that is no longer rendered; MerchantList.test.tsx still passes searchTerm instead of the required status and contains a placeholder assertion. Unused imports and the unfinished RefreshButton are additional type/lint review items.
6. The source proxy target remains http://127.0.01:18080; canonicalizing it to http://127.0.0.1:18080 and verifying it is a pending configuration exercise.
7. Custom hooks, further React hooks, integration tests, accessibility review and performance measurements remain future lessons.

## Publication verification

- Selected frontend source, assets, configurations, tests and practice files were copied and compared byte-for-byte with the learner's current files.
- Application code was not edited to prepare the publication. Repository documentation was updated to describe this checkpoint.
- No frontend tests, production build or fresh-checkout application run were executed for this publication. A passing build or suite is not claimed.
- Selected publication files were scanned for credential patterns, private-key blocks, personal absolute paths and personal contact strings. No matches were found. This is a bounded publication check, not a security audit.
- Recordings, local editor settings, personal study instructions, credentials, dependency folders and generated output are excluded.

## Earlier backend checks — 23 November 2026, not rerun

- Java and test sources compiled with release target 21 on the locally installed JDK 25.
- The default Maven suite reported 44 tests, 10 errors and 13 skipped. Errors were in Part4BoundaryTest, where JPA/Hibernate initialization encountered a mocked DataSource without a real JDBC connection.
- Live PostgreSQL and Kafka suites were not enabled.
- A read-only local merchant scroll request returned HTTP 200 with 50 merchants and a next cursor during that earlier publication.

The [23 November checkpoint](docs/checkpoints/2026-11-23.md) is retained as historical context. Its frontend limitations describe that earlier version, not the current source.
