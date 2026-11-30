# PayMesh frontend tests

- `unit/merchants`: request construction and response handling with mocked fetch.
- `unit/payments`: future payment validation and request helper tests.
- `integration/payments`: future React form + interaction + API adapter tests with a mocked network boundary.
- `e2e`: reserved for future browser-to-real-backend scenarios; no browser runner is installed yet.
- `setup.ts`: DOM matchers, cleanup, and restored global mocks after each test.

Vitest discovers `tests/**/*.{test,spec}.{ts,tsx}`. React Testing Library tests
interactions from the user's perspective. A component test with mocked fetch is
not an end-to-end database test.

The two merchant API checks were added to verify tooling and existing behavior;
they are not evidence of learner-independent coding or test-first development.
No payment feature tests or implementation have been written for the learner.

```sh
npm run test
npm run test:run
npm run test:coverage
npm run typecheck
npm run lint:app
npm run lint
npm run check
```

`lint:app` checks src; `lint` also checks the learning exercises. Existing unused
variables in `practice/js-ts-practice.ts` are retained for review, not suppressed.
Coverage opens at `coverage/index.html`; executed lines are not proof of good assertions.
