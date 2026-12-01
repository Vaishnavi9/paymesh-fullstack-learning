# Learning checkpoint — 1 December 2026

This publication preserves the current frontend source and practice exercises.
The learner explicitly delegated completion of the payment form fields and their
constraints. Other application code was copied without silently repairing older
exercises. The published backend source is unchanged.

## Current screens

- `/` and `/merchants` render MerchantPaginationPractice. It requests ACTIVE
  merchants using zero-based page and size parameters, initially page 0 and size 3.
- Previous, Next, Last and page-size controls are implemented. Changing page size
  resets the requested page to zero. A local effect guard ignores outdated success,
  error and finalization updates; it does not abort the network request.
- `/payments/new` renders PaymentFormPractice using Material UI. One typed draft
  object holds merchantId, merchantReference, currencyCode and amountMinor.
- Merchant ID requires canonical UUID formatting. The reference is required,
  limited to 80 characters and cannot contain only whitespace. The form offers
  EUR and USD. Amounts are entered as text in state, with browser constraints for
  positive whole numbers up to Number.MAX_SAFE_INTEGER.
- Check inputs invokes native browser validation and displays local feedback.
  Clear form resets all fields. No payment is created by the rebuilt form.
- A separate createPayment helper sends JSON and an Idempotency-Key header to
  `/api/v1/practise/payments`, checks the HTTP result and validates the basic
  response fields. It is not connected to this form yet.
- Earlier merchant loading, focus-ref, custom-hook and JavaScript exercises remain
  in the source for further practice.

## Next exercise

Build the request from the validated form draft, preserving correct numeric types
and retry identity. Connect POST, display pending/success/error feedback, then
read payments through the actual GET contract and render the created payment.
Inspect the matching backend contract before connecting each request. Backend
existence checks, authorization and idempotent retry behavior cannot be established
by frontend input constraints alone.

## Verification

- PaymentFormPractice passes an isolated TypeScript check and ESLint in the
  existing development environment.
- The application-wide TypeScript check fails on unrelated existing files:
  unused state in RefreshButton, an unused isMerchant helper, unused test imports,
  and a MerchantList test passing searchTerm rather than status.
- The learner previously reported successful merchant requests, page navigation
  and a page-size change producing `page=0&size=10` in DevTools. These are manual
  observations, not a fresh-checkout automated end-to-end test.
- The completed payment form has not been freshly browser-tested during this
  publication. No full test suite or production build is claimed to pass.
- Changed application/configuration files were compared byte-for-byte with the
  current practice folder. A bounded scan found no obvious credential patterns
  or personal filesystem paths in selected source files.
- Recordings, editor settings, personal learning instructions, dependency folders,
  coverage reports and generated output are excluded.

## Known learning tasks

1. Merchant page JSON is asserted as MerchantPage after only checking the outer
   object and content array. Item and pagination metadata validation are incomplete.
2. The older MerchantList exercise starts isCurrent as false and changes it to true
   in cleanup. This rejects current responses and can accept stale ones; catch and
   finally also lack that guard. This component is not used by the current routes.
3. Numbered pagination retains old data during requests and failures; the label
   follows the requested page. Retry, empty/out-of-range behavior and stale-data
   presentation still need deliberate handling.
4. Existing tests need updating for the current routes and component contracts.
5. The proxy uses `http://127.0.01:18080`. Local requests were reported working;
   portability and canonicalizing the address remain configuration exercises.
6. Form submission, payment list rendering, PUT/PATCH forms, field-specific server
   errors, concurrency handling, and broader accessibility checks are pending.

Historical notes: [30 November](docs/checkpoints/2026-11-30.md) and
[23 November](docs/checkpoints/2026-11-23.md). These describe earlier checkpoints.
