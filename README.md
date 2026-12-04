# Shopping Cart Core

This repository contains a framework-independent Python shopping-cart core for Jira ticket EPMCDMETST-76207.

The core supports adding one available product unit, incrementing an existing product line on repeat adds, returning the Jira success or out-of-stock message, and refreshing cart name, price, and availability from a catalog port. Temporary catalog outages are surfaced as `CatalogUnavailableError`, not as out-of-stock results; add and view failures do not mutate stored cart state or return stale data.

## Run Tests

The existing pytest configuration refers to a Django project that is not present in this workspace. Run the core-only suite with the Django plugin disabled and without syncing dependencies:

```powershell
uv run --no-sync pytest -v -p no:django
```

## Integration Boundary

This ticket does not include a storefront, production product catalog, inventory reservation, durable cart storage, authentication, guest-cart persistence or merge, or checkout application. `ProductCatalog` and `CartRepository` are integration ports; the test suite uses in-memory fakes. A production catalog adapter must translate temporary provider failures to `CatalogUnavailableError`. Missing-product policy remains deferred. A host application must supply a trusted cart owner and enforce checkout restrictions for unavailable items.