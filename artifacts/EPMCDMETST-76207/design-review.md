# Design Review: EPMCDMETST-76207 — Add Items to Shopping Cart

## Review Scope and Source References

Reviewed the Python cart-core proposal in [architecture.md](./architecture.md) against [requirements.md](./requirements.md) and the refreshed Jira story [jira_story.md](./jira_story.md). The review covers boundaries, data flow, state consistency, concurrency, security assumptions, and traceability. No production application or integration code exists in the workspace.

## Key Components and Responsibilities

- **Cart domain:** Holds owner-scoped cart lines, quantities, product snapshots, and availability state.
- **Cart application service:** Coordinates product availability and cart add/view operations.
- **Product catalog port:** Supplies current product name, price, and availability; represents temporary provider outages with `CatalogUnavailableError`. A production adapter is deferred.
- **Cart repository port:** Loads and atomically updates carts by owner; durable storage is deferred.
- **In-memory test adapters:** Support deterministic core tests only.
- **Future host/presentation boundary:** Supplies trusted identity, invokes the service, displays messages and cart contents, presents temporary catalog errors distinctly, and blocks checkout for unavailable lines.

## Findings

### 1. End-to-end behavior depends on deferred host integrations

- **Severity:** High — known scope limitation, not a defect in the approved core-only boundary.
- **Component or section:** System Context; Integration and Failure Boundaries.
- **Evidence:** The architecture explicitly defers the web UI, real catalog, durable storage, authentication, and checkout. The message display, cart rendering, and checkout block are assigned to a future host.
- **Risk and impact:** This ticket can deliver and test a Python domain/application core, but cannot by itself demonstrate the Jira's user-facing add, message, or cart-view flows. FR-1, FR-3, FR-4, FR-5, FR-6, FR-7, and presentation of FR-8 remain dependent on later integration tickets.
- **Recommendation:** Keep this scope boundary visible in the implementation plan and release notes; do not describe the core-only implementation as an end-to-end storefront feature.
- **Traceability:** FR-1, FR-3–FR-7; Jira AC1–AC4.

### 2. Missing-product and price data contracts remain deferred

- **Severity:** Medium.
- **Component or section:** Data Model; Integration and Failure Boundaries.
- **Evidence:** The architecture explicitly defers behavior for products missing entirely from the catalog. The product snapshot uses `Decimal` but does not define currency or rounding, which belong to the future catalog/presentation integration.
- **Risk and impact:** A future adapter could otherwise conflate a missing product with a temporary provider outage or render monetary values inconsistently.
- **Recommendation:** Keep missing-product behavior deferred for this ticket. Before implementing the catalog integration, define its missing-product response and currency/rounding contract without treating a temporary outage as out of stock.
- **Traceability:** FR-4–FR-6; NFR-2–NFR-3.

### 3. Inventory can change between availability check and cart update

- **Severity:** Medium — conditional on concurrent catalog/inventory changes.
- **Component or section:** Data Flow; Integration and Failure Boundaries.
- **Evidence:** The add flow checks catalog availability and then performs a separate repository update. No atomic inventory reservation is available in this ticket's scope.
- **Risk and impact:** A product can become unavailable between the check and cart write. The later cart-view/checkout revalidation reduces stale-cart risk but cannot make the add check transactional with inventory.
- **Recommendation:** Treat cart addition as non-reserving and revalidate availability at cart view and checkout. If a later ticket requires guaranteed stock reservation, coordinate the catalog check and reservation through the inventory provider.
- **Traceability:** FR-1, FR-4, FR-6; NFR-2–NFR-3.

### 4. Cart isolation relies on an unimplemented trusted identity boundary

- **Severity:** Medium — integration risk.
- **Component or section:** Security and Consistency; Host application boundary.
- **Evidence:** The core accepts an opaque owner key and relies on a future host to derive it from authenticated identity or a protected guest context. Authentication and guest lifecycle are deferred.
- **Risk and impact:** If a future adapter accepts a client-chosen owner key, users could access or modify another cart, violating NFR-1.
- **Recommendation:** Keep owner-key creation behind a trusted server-side boundary. Add authorization and cross-owner isolation tests when the host adapter is introduced.
- **Traceability:** FR-7; NFR-1.

### 5. Retry semantics for repeated add requests are unspecified

- **Severity:** Low.
- **Component or section:** Cart application service; Cart repository port.
- **Evidence:** Each add action increments quantity, but the architecture does not define how a future caller distinguishes a deliberate second click from a retried request after a timeout.
- **Risk and impact:** A future API retry could increment quantity more than once for one user action.
- **Recommendation:** Decide retry/idempotency behavior with the host API integration. Do not silently deduplicate legitimate repeat clicks in the core.
- **Traceability:** FR-2; NFR-2.

## Agreed Decisions

- **User-confirmed:** Only the product listing page is in scope for adding products; the description's product-details-page mention is excluded for this run.
- **User-confirmed:** One unit is added per action; repeat adds increment the existing product line.
- **User-confirmed:** Guest-cart lifetime and account merge are deferred.
- **User-confirmed:** The cart shows current catalog price when viewed.
- **User-confirmed:** A product that becomes unavailable after addition remains in the cart, is marked unavailable, and cannot proceed to checkout.
- **User-confirmed:** A temporary catalog service failure during add or cart view leaves stored cart state unchanged and is surfaced distinctly, not as out of stock.
- **User-confirmed delivery boundary:** Create the missing Python core and tests; defer external dependencies/integrations to later tickets.
- **Reviewer recommendations, not user decisions:** Define catalog-missing/price semantics, future inventory reservation behavior, and API retry/idempotency policy with their respective integrations.

## Open Questions and Residual Risks

- The repository has no host application, so the exact route/UI behavior and successful display of cart messages cannot be verified in this ticket.
- Guest identity lifetime, cart persistence, and account merge remain explicitly deferred.
- No production catalog adapter exists to prove that upstream failures will be translated to `CatalogUnavailableError`; that adapter behavior remains to be verified in its integration work.
- Missing-product policy, currency, and rounding remain deferred to the catalog integration.
- Inventory is not reserved by cart addition; checkout must revalidate stock.
- A future authenticated host must guarantee that owner keys are trusted and isolated.
- Request retry semantics remain an integration decision.

## Architecture Changes

The architecture specifies `CatalogUnavailableError` as the distinct temporary-provider failure contract and traces FR-8/NFR-5. No further architecture edits were necessary during this review.

## References

- [Architecture](./architecture.md)
- [Requirements](./requirements.md)
- [Jira story](./jira_story.md)
- Jira ticket: [EPMCDMETST-76207](https://jiraeu.epam.com/browse/EPMCDMETST-76207)
