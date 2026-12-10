# Code Review: EPMCDMETST-76207 — Add Items to Shopping Cart

## Summary

**Overall: FAIL for end-to-end Jira acceptance; PASS for the implemented framework-independent core behavior.** The core now includes typed temporary catalog failure propagation and non-mutating add/view behavior. The approved scope defers the listing/cart UI, production catalog, durable storage, authentication, and checkout integrations, so the user-facing Jira flows cannot be demonstrated in this workspace.

Reviewed `src/cart/`, `tests/unit_tests/`, `README.md`, and the existing `pyproject.toml`. No production integration code was present to review.

## Review Categories

### Correctness — FAIL

Core behavior matches the approved scope: adds one available unit, increments a repeated product line, returns the exact Jira messages, refreshes current product data on view, retains unavailable lines with checkout eligibility disabled, and propagates the distinct temporary catalog error before any cart mutation. However, the Jira's visible listing-page action, message display, cart page, and user identity behavior are not connected to a host application. These acceptance criteria are not end-to-end complete in this ticket. Evidence: `src/cart/service.py:39` and `src/cart/service.py:61` expose core operations only; `README.md:15` lists the missing integrations.

### Security — NOT VERIFIED

The service validates that owner identifiers are non-empty, and the repository contract is owner-scoped. It does not authenticate or authorize the caller; it relies on a future host to supply a trusted owner key. No host boundary exists to verify cross-user access controls. Evidence: `src/cart/service.py:39`, `src/cart/ports.py:17`.

### Error Handling — PASS, with integration limitations

Invalid catalog return values and mismatched product identifiers raise explicit contract errors (`src/cart/service.py:76`). `CatalogUnavailableError` is a distinct catalog-port error (`src/cart/ports.py:9`) and propagates through add/view without a repository update or stale-data fallback; focused tests cover both paths. Future adapters must translate temporary provider failures to this type. Missing-product behavior remains explicitly deferred and is not conflated with out-of-stock.

### Test Coverage — PASS for the core; integrations NOT COVERED

The suite covers validation, repeated adds, non-mutating out-of-stock handling, current-price refresh, later stock loss, owner isolation, typed temporary catalog failures on add and view with unchanged stored state, and atomic updates through a thread-safe test repository. `uv run --no-sync pytest -v -p no:django`: **24 passed**, with one pytest configuration warning. UI, authentication, durable storage, live catalog, and checkout behavior are not covered because those integrations are deferred.

### Code Clarity — PASS

The cart models, ports, service, and outcome types have focused responsibilities and descriptive names. Data is immutable at the model layer, and the service has a small surface area.

### DRY Principle — PASS

Identifier validation is shared. The service centralizes catalog contract checks, and cart quantity/availability behavior is implemented in the domain aggregate rather than duplicated in callers.

### Dependency Safety — NOT VERIFIED

No dependency vulnerability audit was performed. The current project manifest declares Django and test dependencies, but the cart core adds no runtime or third-party dependency. Dependencies were not synchronized or installed during this run. No claim is made that the declared versions are vulnerability-free.

## Findings

### 1. User-facing acceptance criteria remain unimplemented

- **Severity:** High — known, user-approved scope limitation.
- **Affected area:** `src/cart/service.py:39`, `src/cart/service.py:61`; `README.md:15`.
- **Impact:** The core returns result data but does not connect to a product listing page, render the exact messages, provide a cart page, or enforce checkout restrictions in a host application. The Jira story is not end-to-end complete.
- **Recommendation:** Keep the deferred UI, catalog, persistence, authentication, and checkout work in follow-up tickets; do not describe this core as a completed storefront feature.

### 2. Cart ownership depends on a future trusted caller

- **Severity:** Medium — conditional integration risk.
- **Affected area:** `src/cart/service.py:39`; `src/cart/ports.py:17`.
- **Impact:** A future adapter that accepts arbitrary client-supplied owner identifiers could expose or modify another user's cart.
- **Recommendation:** Derive owner keys from authenticated server-side identity or a protected guest context and add authorization/isolation tests with the host integration.

### 3. Production catalog adapter and missing-product policy are deferred

- **Severity:** Medium — deferred integration contract.
- **Affected area:** `src/cart/ports.py:9`; `src/cart/ports.py:13`; `src/cart/service.py:76`.
- **Impact:** No production adapter exists to prove upstream outages are translated to `CatalogUnavailableError`. Missing-product policy is also intentionally outside this ticket and must not be inferred from temporary provider failures.
- **Recommendation:** In the later catalog integration, map temporary provider outages to `CatalogUnavailableError` and decide missing-product behavior separately. Do not silently map either condition to the Jira out-of-stock message.

## Validation Evidence

- Pylance Python syntax checks reported no errors for the changed source and test files.
- Pylance workspace diagnostics returned no items.
- Core test command: `uv run --no-sync pytest -v -p no:django` — **24 passed**, 1 warning.
- The unmodified project's pytest configuration sets `DJANGO_SETTINGS_MODULE` to a missing `cart_project.test_settings`; running without `-p no:django` fails before test collection. The Django plugin was disabled for the framework-independent core tests. Dependencies were not synchronized or installed.
- No dependency vulnerability scan or production integration test was performed.

## References

- [Requirements](./requirements.md)
- [Architecture](./architecture.md)
- [Design review](./design-review.md)
- [Implementation plan](./impl-plan.md)
- Jira ticket: [EPMCDMETST-76207](https://jiraeu.epam.com/browse/EPMCDMETST-76207)
