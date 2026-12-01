# PayMesh full-stack learning

Hands-on Java/Spring Boot/PostgreSQL and React/TypeScript practice, built one small step at a time. This public repository contains the backend and frontend source checkpoints for the learning series. It is a work in progress, not a production-ready payment platform.

## Projects

- [`backend/`](backend/): Spring Boot merchant APIs, JPA mapping, PostgreSQL query practice, and the earlier JDBC payment-acceptance/outbox exercise. Optional SQS and Kafka configuration is retained.
- [`frontend/`](frontend/): React + TypeScript learning checkpoints for numbered merchant pagination, React Router and a typed Material UI payment form. Earlier merchant loading and hook exercises remain available in the source.
- [`backend/practice-db/payment-gateway/`](backend/practice-db/payment-gateway/): SQL schema and fictional seed data, including 10,000 additional merchants.
- [`backend/diagrams/`](backend/diagrams/): schema and persistence-context study diagrams. Some lesson notes describe earlier checkpoints; use the current Java source and the endpoint contract below for current behavior.

## Current merchant contract

The application uses port `18080` and the `/api` context path when the `db` profile is active without `acceptance`.

```http
GET /api/v1/merchants/scroll?status=ACTIVE
```

The response has `items`, `hasNext`, and `nextCursor`. Each merchant has `merchantId`, `merchantCode`, `displayName`, `status`, and `createdAt`. UUIDs and timestamps are JSON strings. The scroll query returns at most 50 merchants ordered by display name, then merchant ID.

For the next batch, send the previous response's `nextCursor.displayName` as `afterName` and `nextCursor.merchantId` as `afterId`, together with the same status. Both cursor parameters must be provided together. Build query strings with `URLSearchParams` so names containing spaces are encoded. The final batch has `hasNext: false` and `nextCursor: null`.

`ACTIVE` and `PAUSED` are the merchant statuses in this practice schema. A cursor is a position in this ordering; it does not provide a snapshot across separate requests. No measured performance improvement is claimed.

## Local prerequisites

- JDK 21 or a compatible newer JDK, and Maven.
- PostgreSQL 17 for the documented mapping exercises; `psql` for the seed scripts.
- Node.js 24 and npm for the frontend checkpoint. The frontend lockfile is included.

## Run the merchant backend

Use a fresh, disposable `paymesh_mapping_lab` database. The following example assumes PostgreSQL is listening on port `25432`; adjust the port and username for your own setup. Use your own password locally, never a committed password.

```sh
cd backend
export DB_URL='jdbc:postgresql://127.0.0.1:25432/paymesh_mapping_lab'
export DB_USER='your-local-database-user'
export DB_PASSWORD='your-local-database-password'

psql -h 127.0.0.1 -p 25432 -U "$DB_USER" -d paymesh_mapping_lab -f practice-db/payment-gateway/001_schema.sql
psql -h 127.0.0.1 -p 25432 -U "$DB_USER" -d paymesh_mapping_lab -f practice-db/payment-gateway/002_seed.sql
psql -h 127.0.0.1 -p 25432 -U "$DB_USER" -d paymesh_mapping_lab -f practice-db/payment-gateway/004_seed_merchants_10000.sql

mvn spring-boot:run -Dspring-boot.run.profiles=db
```

The schema and seed scripts are explicit setup steps, not automatic application startup migrations. `001_schema.sql` expects the schema not to exist. Do not run it against an existing application database. The source's optional `config/database-local.properties` file is deliberately excluded; an empty example is included instead.

Test the backend:

```sh
curl 'http://127.0.0.1:18080/api/v1/merchants/scroll?status=ACTIVE'
```

The earlier payment-acceptance exercise uses separate profiles and SQL. See [`backend/README.md`](backend/README.md); it is not the merchant mapping database setup. AWS credentials, authentication and production authorization are not provided by this repository.

## Run the frontend learning checkpoint

```sh
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite. `/` and `/merchants` display numbered pagination, initially requesting ACTIVE merchants with page 0 and size 3. Previous, Next, Last and page-size controls update the request. `/payments/new` displays the Material UI payment form; Check inputs performs browser validation, and Clear form resets the draft. This rebuilt form does not submit a payment yet.

This is the learner's source checkpoint, including unfinished exercises and diagnostic console messages. The numbered-pagination effect ignores outdated results, but the older MerchantList exercise has an inverted cleanup guard. Some component tests still describe earlier versions of the screen. The backend was not updated in this frontend checkpoint, and a fresh-checkout end-to-end run is not claimed. See [`CHECKPOINT.md`](CHECKPOINT.md) for known issues and checks.

Configuration responsibilities:

- `frontend/vite.config.ts`: the development server and the development-only `/api` proxy to Spring.
- `frontend/src/features/merchants/api/merchantApi.ts`: the endpoint path and HTTP request, with status supplied by the caller.
- `backend/src/main/resources/application*.properties`: server settings and environment-driven backend connection settings.
- `backend/config/database-local.properties`: optional local secrets file, ignored by Git and not included.

Do not put database passwords or AWS credentials in frontend code. Browser-delivered configuration is public. A Vite development proxy is not a production deployment configuration.

## Checkpoint and validation

See [`CHECKPOINT.md`](CHECKPOINT.md) for the current implementation gaps and the checks performed for this publication. A passing request in the existing local environment is not proof that a fresh checkout has been tested end to end.

## Watch and connect

- [Infinite Scrolling #1: Spring Boot Window & Keyset Pagination](https://youtu.be/xJOmslV7yMc)
- [Vaishnavi Dhanwade on LinkedIn](https://www.linkedin.com/in/vaishnavi-dhanwade/)

The backend and frontend are together here so viewers can follow the same API contract across both sides. Personal learning instructions, local credentials, recordings, dependency folders, build output and unrelated workspace history are excluded.
