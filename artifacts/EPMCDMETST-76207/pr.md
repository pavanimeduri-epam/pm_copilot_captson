# PR: EPMCDMETST-76207 — Add Items to Shopping Cart

## Summary

Adds a framework-independent Python shopping-cart core for the agreed portion of EPMCDMETST-76207 and a mandatory human review checkpoint to each SDLC agent instruction. The core supports adding one available product unit, incrementing repeated additions, returning the required success/out-of-stock messages, and refreshing cart product data.

This is not an end-to-end storefront implementation. The user-approved scope defers host application and external service integrations to later tickets.

### Latest Diff

This revision adds the same Human-in-the-Loop (HITL) checkpoint to all eight files under `.github/agents/`. After generating its output, each agent must show key highlights, request explicit user approval before continuing, and revise/re-prompt when feedback is provided.

## Branch Details

- **Base:** `main`
- **Head:** `EPMCDMETST-76207`

## Changes Made

- Added immutable product, cart, and cart-line models with identifier, price, quantity, and uniqueness validation.
- Added catalog and cart repository protocols plus a cart service that handles add/view operations and surfaces temporary catalog outages as `CatalogUnavailableError`.
- Added domain behavior for repeat-add quantity increments, non-mutating out-of-stock rejection, current-price refresh, and unavailable-line checkout eligibility.
- Added focused unit tests for model validation, outcomes, cart isolation, temporary catalog failures on add and view, unchanged cart state on failure, price refresh, stock changes, and concurrent updates using in-memory test doubles.
- Added the mandatory HITL review, explicit approval gate, and feedback iteration instructions to all eight SDLC agent files.
- Replaced the README with documentation for the core-only implementation and its deferred integrations.
- Added Jira requirements, architecture, design review, implementation plan, code review, verification, and this PR description under `artifacts/EPMCDMETST-76207/`.

## Changelog

- Added a reusable Python cart core and unit-test coverage.
- Added distinct temporary catalog outage handling; outage errors do not become out-of-stock outcomes or mutate stored cart state.
- Added a consistent human approval checkpoint to every SDLC agent before its output can move to the next stage.
- Documented that product-listing UI, cart rendering, real catalog/inventory, authentication, durable storage, guest-cart lifecycle, and checkout enforcement are not included in this ticket.

## Test Evidence

- `uv run --no-sync pytest -v -p no:django` — **24 passed**, 1 warning, 0 failed.
- Python syntax checks reported no errors; Pylance workspace diagnostics returned no items.
- The pre-implementation quality gate passed.
- Generated Phase 1–8 artifacts passed structural, content, traceability, and placeholder checks.
- Latest documentation-only diff: `git diff --check` passed; no test suite was run for the instruction-text change.
- `uv run --no-sync pytest -v` is blocked before test collection: `pytest-django` cannot find `cart_project` or a Django `manage.py`. The Django plugin was disabled for the core-only test run. Dependencies were not synchronized or installed.

## Known Limitations

- No listing-page action, cart page, or user-facing rendering is connected; the service returns outcome data only.
- No production catalog, inventory, persistence, authentication, guest-session, or checkout adapter is included.
- A production catalog adapter must translate temporary provider failures to `CatalogUnavailableError`; missing-product policy remains deferred.
- Product-details-page addition is excluded for this run. Guest-cart lifetime and account merge are deferred.
- Inventory is not reserved on add; a future checkout integration must revalidate stock and block unavailable lines.
- Catalog not-found semantics, currency/price formatting, and request retry behavior remain integration decisions.
- The code review is **FAIL** for end-to-end Jira acceptance because the user-facing integrations are deferred. Core behavior passed its tests; security and dependency safety remain **NOT VERIFIED**.
- No dependency vulnerability scan or production integration test was performed.

## Reviewer Checklist

- [ ] Confirm the listing page supplies a trusted owner and product identifier to the core.
- [ ] Implement and test production catalog and durable repository adapters; preserve atomic per-owner updates.
- [ ] Derive owner identity server-side and add authenticated cross-owner access tests.
- [ ] Render the required messages and cart name/current-price/quantity in the host application.
- [ ] Revalidate inventory at cart view and checkout; prevent checkout of unavailable lines.
- [ ] Translate temporary production catalog outages to `CatalogUnavailableError` and decide missing-product behavior separately.
- [ ] Define catalog not-found, currency/rounding, and request retry semantics with the integration owners.
- [ ] Add end-to-end tests when the host application and adapters are available.

## References

- [Jira story](./jira_story.md)
- [Requirements](./requirements.md)
- [Design review](./design-review.md)
- [Implementation plan](./impl-plan.md)
- [Code review](./code-review.md)
- [Test results](./test-results.md)
- Jira ticket: [EPMCDMETST-76207](https://jiraeu.epam.com/browse/EPMCDMETST-76207)
