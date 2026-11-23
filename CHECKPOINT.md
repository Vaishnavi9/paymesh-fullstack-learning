# Learning checkpoint — 23 November 2026

This is a source snapshot of the learner's current projects. Application code is preserved as written; publication preparation does not silently complete the exercises.

## Implemented and observed

- The Spring merchant controller includes detail, optional-filter pagination, search and keyset scrolling endpoints.
- A read-only request to the running local backend's `/api/v1/merchants/scroll?status=ACTIVE` returned HTTP 200, 50 merchants, `hasNext: true` and a next cursor during preparation.
- The React/Vite starter is present. A merchant fetch function and response-type exercise have been started.
- The SQL files contain generated fictional practice records, not a database export.

## Frontend work still in progress

At the source checkpoint, the following are deliberate next debugging exercises, not working behavior:

1. The merchant type is declared as `Merchnat`, while the window type refers to `Merchant`.
2. The type file is at `src/features/types.ts`, but the API file imports `../api/types`; that path does not resolve to the type file.
3. The request path is `/api/merchants/scroll`, but the backend path includes `/v1`: `/api/v1/merchants/scroll`.
4. The development proxy has been added. Its target is written as `http://127.0.01:18080`; use the explicit address `http://127.0.0.1:18080` in the connection exercise and verify the request in the browser. The proxy path still requires the corrected endpoint path above.
5. The starter `App.tsx` does not yet consume or display merchants. Loading/error states, cursor requests and infinite scrolling are later exercises.
6. A TypeScript return annotation does not validate untrusted JSON at runtime; response validation remains a later step.

These limitations are visible so the repository is not mistaken for a completed production application. The active learning folders were not changed while preparing this publication.

## Checks

- Frontend application type check: **failed** with two errors, the unresolved type import and the undefined `Merchant` name described above. The frontend production build is not passing at this checkpoint.
- Backend Java and test sources: **compiled** with release target 21 on the locally installed JDK 25.
- Backend default Maven suite: **44 tests, 10 errors, 13 skipped** (21 passed). The ten errors are in `Part4BoundaryTest`: its application context tries to initialize JPA/Hibernate against a mocked DataSource without a real JDBC connection. The existing mock-based test setup needs to be adapted to the JPA additions; this is not evidence of a successful integration test.
- The live PostgreSQL and Kafka suites were **not enabled**. They are opt-in and distinct from the mocked-boundary tests.
- The source publication was checked for known credential-token patterns, private-key blocks, the local database password, and personal absolute paths. No matches remained in the selected publication files. This is a bounded check, not a security audit of the application.
