# Implementation Plan: EPMCDMETST-76207 — Add Items to Shopping Cart

## Plan Context

- **Approved scope:** Create a framework-independent Python cart core and unit tests because the workspace has no application source. Do not add external service integrations or third-party runtime dependencies; the user deferred those to later tickets.
- **Functional boundary:** Listing-page add behavior is represented by a core use case. No web page, authentication system, catalog provider, durable store, or checkout application exists to integrate.
- **Execution order:** Data Models → Core Logic → Interfaces → Tests. Every task below lists its prerequisites and an observable completion condition.

## Data Models

### DM-01 — Define cart and product value types

- **Priority:** P1
- **Dependencies:** None
- **Deliverables:** `src/cart/__init__.py`, `src/cart/models.py`
- **Work:** Define product snapshots, cart lines, and an owner-scoped cart. Represent prices with `Decimal`; validate non-empty identifiers, finite non-negative prices, and positive integer quantities. Keep at most one line per product and expose availability/checkout eligibility.
- **Completion criteria:** Model tests can construct valid values and reject invalid identifiers, prices, and quantities; cart lines remain unique by product identifier.
- **Traceability:** FR-2, FR-5, FR-6, NFR-1, NFR-2, Jira AC4.

## Core Logic

### CL-01 — Implement cart aggregate operations

- **Priority:** P1
- **Dependencies:** DM-01
- **Deliverables:** Cart operations in `src/cart/models.py` or a directly related domain module.
- **Work:** Add one unit for an available product; increment the existing line on repeat add; leave the cart unchanged for an unavailable add; refresh a line with current product data while retaining it when marked unavailable.
- **Completion criteria:** Repeated available adds produce one line with the expected quantity; rejected adds do not mutate the cart; later unavailability retains the line and makes it ineligible for checkout.
- **Traceability:** FR-2, FR-4, FR-5, FR-6, NFR-2, NFR-3.

## Interfaces

### IF-01 — Define provider and repository ports

- **Priority:** P1
- **Dependencies:** DM-01, CL-01
- **Deliverables:** `src/cart/ports.py`
- **Work:** Define Python `Protocol` contracts for obtaining current product data and atomically updating a cart by owner. Define `CatalogUnavailableError` as the typed signal for temporary provider outages, distinct from an out-of-stock product snapshot.
- **Completion criteria:** The service can depend on typed ports without importing a web framework, database driver, or third-party package; repository contract states that per-owner mutation is atomic.
- **Traceability:** FR-1, FR-4, FR-5, FR-8, NFR-1, NFR-2, NFR-5.

### IF-02 — Implement cart application service and outcomes

- **Priority:** P1
- **Dependencies:** IF-01
- **Deliverables:** `src/cart/service.py`
- **Work:** Implement add and view operations. Check current product availability before mutation, use the atomic repository operation, refresh name/price/availability for cart views, and return outcomes containing the exact Jira messages. Propagate `CatalogUnavailableError` without stale-data fallback or cart mutation.
- **Completion criteria:** Available add returns “Product added to cart successfully.”; out-of-stock add returns “Product is out of stock.” without a repository write; temporary catalog errors remain distinguishable for add and view and do not alter stored cart state; successful view returns current product name/price/quantity and availability state.
- **Traceability:** FR-1–FR-6, FR-8, NFR-2–NFR-3, NFR-5, Jira AC1–AC4.

### IF-03 — Document the core and use existing local test discovery

- **Priority:** P2
- **Dependencies:** IF-02
- **Deliverables:** Updated `README.md`.
- **Work:** Replace the empty README with concise package scope, limitations, and local test instructions. Preserve the existing `pyproject.toml` and use its pytest discovery settings without changing or syncing dependencies.
- **Completion criteria:** Documentation accurately describes the core-only boundary and `uv run --no-sync pytest -v -p no:django` discovers the unit suite.
- **Traceability:** User-approved delivery boundary; FR-1–FR-8.

## Tests

### T-01 — Cover model and aggregate behavior

- **Priority:** P1
- **Dependencies:** DM-01, CL-01
- **Deliverables:** `tests/unit_tests/test_cart_models.py`
- **Work:** Test validation, one-line-per-product behavior, quantity increment, non-mutating rejection, and unavailable-line checkout eligibility.
- **Completion criteria:** Tests cover valid and invalid model inputs plus the stated add and stock-state behaviors.
- **Traceability:** FR-2, FR-4, FR-6, NFR-2–NFR-3.

### T-02 — Cover service behavior with test doubles

- **Priority:** P1
- **Dependencies:** IF-01, IF-02
- **Deliverables:** `tests/unit_tests/test_cart_service.py`
- **Work:** Use in-memory catalog/repository fakes in tests to verify exact outcome messages, owner isolation, current-price refresh, unavailable product behavior, `CatalogUnavailableError` propagation for add and view, unchanged stored state on those errors, and atomic repeated adds.
- **Completion criteria:** Tests demonstrate the core contract without relying on real catalog, database, auth, UI, or checkout services; add and view failures remain distinct from out-of-stock.
- **Traceability:** FR-1–FR-8, NFR-1–NFR-3, NFR-5, Jira AC1–AC4.

### T-03 — Run focused and required verification

- **Priority:** P1
- **Dependencies:** T-01, T-02, IF-03
- **Deliverables:** Test execution evidence in `artifacts/EPMCDMETST-76207/test-results.md`.
- **Work:** Run `uv run --no-sync pytest -v -p no:django` to use the existing environment without dependency synchronization or the absent Django project, then validate generated Markdown artifacts for structure, non-empty sections, traceability, and unresolved placeholders.
- **Completion criteria:** All core tests pass and required artifact checks are recorded accurately; any environment or test failure is reported without a success claim.
- **Traceability:** Verification-agent instructions and this plan.

## Blocked Work Summary

| ID | Deferred work | Blocker/dependency | Downstream impact |
|---|---|---|---|
| B-01 | Connect add behavior to a product listing page and render user messages | No host application or UI exists; this is outside the user-approved core-only scope. | Jira's end-to-end listing flow and visible messages cannot be demonstrated in this ticket. |
| B-02 | Connect real product, price, and inventory data; reserve stock if required | No catalog/inventory provider or integration details exist; external dependencies are deferred. The adapter must translate temporary provider failures to `CatalogUnavailableError`; missing-product policy remains deferred. | Runtime availability and current-price behavior depend on a later catalog integration. |
| B-03 | Add durable cart persistence, authentication, and guest identity lifecycle/merge | No application storage or identity provider exists; guest lifecycle/merge was explicitly deferred. | Core owner scoping is testable, but cross-request persistence and production authorization are not delivered. |
| B-04 | Render the cart page and enforce checkout restrictions for unavailable items | No cart UI or checkout application exists. | FR-5/FR-6 are exposed by the core but require a later host integration for user-visible enforcement. |

These are intentionally deferred integration items, not implementation tasks for this ticket. The implementation must not claim that they are complete.

## References

- [Requirements](./requirements.md)
- [Architecture](./architecture.md)
- [Design review](./design-review.md)
- [Jira story](./jira_story.md)
- Jira ticket: [EPMCDMETST-76207](https://jiraeu.epam.com/browse/EPMCDMETST-76207)
