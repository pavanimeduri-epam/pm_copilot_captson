# Architecture: EPMCDMETST-76207 — Add Items to Shopping Cart

## System Context

The workspace has no existing application source or runtime configuration to extend. Per the user's scope decision, this ticket will create a small, framework-independent Python cart core and tests. External catalog, durable storage, authentication, web UI, and checkout integrations are deferred to later tickets; no third-party dependencies are introduced here.

The cart core accepts a trusted, opaque owner key from a future host application. It does not authenticate users or decide how long guest identity lasts. Only listing-page add-to-cart behavior is in scope. Success and out-of-stock messages are returned as outcomes for a future presentation layer; temporary catalog failures are surfaced separately as typed errors.

## Components and Responsibilities

- **Cart domain (`Cart`, `CartLine`):** Represents an owner's cart, product identifiers, last-known product display data, unit quantity, and availability state. Enforces positive quantities and one line per product.
- **Cart application service (`CartService`):** Implements add-product and view-cart use cases. It asks the catalog port for current product data, rejects unavailable products without changing the cart, adds one unit or increments an existing line, and refreshes current price and availability on cart view.
- **Product catalog port (`ProductCatalog`):** Defines how a host integration supplies a product's name, current price, and availability. A temporary provider outage is represented by `CatalogUnavailableError`, distinct from a product snapshot whose availability is false. No production catalog adapter is included.
- **Cart repository port (`CartRepository`):** Defines cart retrieval and an atomic per-owner update operation so concurrent adds cannot lose quantity increments. No durable production adapter is included.
- **In-memory test adapters:** Provide deterministic catalog and cart repository implementations for unit tests only; they are not production persistence.
- **Cart outcome/presentation boundary:** Exposes success, out-of-stock, and cart-view data. A future UI maps success to “Product added to cart successfully.” and an unavailable add to “Product is out of stock.” Temporary catalog failures remain a distinct error outcome.
- **Host application boundary (future):** Supplies a trusted owner key, invokes the service from the product listing page, renders the cart, and prevents checkout of unavailable lines. No host application exists in this workspace.

## Data Flow

```mermaid
flowchart LR
    Listing["Future product listing page"] --> Host["Future host adapter"]
    Host --> Service["CartService"]
    Service --> Catalog["ProductCatalog port"]
    Service --> Repository["CartRepository port"]
    Repository --> Cart["Cart domain"]
    Service --> Outcome["Cart outcome"]
    Outcome --> Host
    CartView["Future cart page"] --> Host
```

For an add, the host supplies the owner key and product identifier. `CartService` obtains the current product state from `ProductCatalog`; if the product is out of stock, the service returns an unavailable outcome without writing. If the catalog service is temporarily unavailable, it surfaces a distinct error before any repository update. Otherwise it asks `CartRepository` to atomically add one unit to the owner's cart, incrementing the existing product line when present. The host can render the outcome using the required success message.

For a cart view, the service loads the cart and refreshes each line's price and availability from the catalog. It preserves unavailable lines, marks them unavailable, and exposes checkout eligibility as false for those lines. A future cart page renders product name, current price, quantity, and availability.

## Data Model

- **Owner key:** Opaque identifier supplied by a trusted caller. Authentication, guest lifetime, and account merge are outside this ticket.
- **Product snapshot:** Product identifier, display name, current unit price represented with `Decimal`, and availability.
- **Cart line:** Product identifier, last-known product snapshot, positive integer quantity, and current availability state.
- **Cart:** Owner key and a collection with at most one line per product identifier.
- **Unavailable outcome:** Explicit result for an add rejected because the current catalog state is out of stock.

## Integration and Failure Boundaries

- Catalog lookup failures must be surfaced as errors; they must not be converted into a successful add or a false out-of-stock result.
- The catalog adapter must raise `CatalogUnavailableError` for temporary service unavailability, distinct from a product snapshot whose availability is false. The service must propagate that distinct error without mutating stored cart state or substituting stale data.
- The same temporary catalog failure during cart view must be surfaced; the service must not return a cart with stale prices or availability as if it were current.
- An unavailable product at add time must not mutate the cart.
- The repository update must be atomic for one owner's cart. The in-memory test adapter can enforce this locally; a future durable adapter must provide equivalent concurrency control.
- If an item becomes unavailable after it is added, retain its line and mark it unavailable. A future host checkout must revalidate inventory and block that line.
- Guest-cart persistence/merge, real product data, durable storage, authentication, web routes, checkout, and browser behavior are not implemented in this ticket.
- Behavior for a product missing entirely from the catalog is deferred to separate error-handling work; it must not be silently treated as out of stock or as a successful lookup.

## Security and Consistency

- The core accepts an owner key only from the host boundary; a future web adapter must derive it from authenticated server-side identity or a protected guest context, not trust an arbitrary client-supplied owner identifier.
- Repository operations are scoped by owner key so separate carts cannot be mixed.
- Unavailable-add handling is non-mutating; repeated available adds are applied atomically.
- No credentials, payment data, or sensitive account fields belong in cart records or user-facing outcomes.

## Requirements Traceability

| Requirement | Architecture coverage |
|---|---|
| FR-1: Add available product from listing page | Host boundary invokes `CartService`; catalog port verifies current state. |
| FR-2: Add one unit; repeated add increments line | Cart service and atomic repository update enforce one unit per call and one line per product. |
| FR-3: Exact successful-add message | Success outcome is mapped by the future host/presentation boundary. |
| FR-4: Reject out-of-stock add and show exact message | Catalog availability check returns a non-mutating unavailable outcome; future host maps the exact message. |
| FR-5: Cart name, current price, and quantity | Cart-view flow refreshes product data and returns line details. |
| FR-6: Preserve later unavailable line and block checkout | Cart view retains and marks the line; future host checkout must enforce the eligibility state. |
| FR-7: Guest and registered access; lifecycle deferred | Opaque owner key supports either caller without embedding auth or guest-lifecycle policy. |
| FR-8: Handle catalog service failure | Catalog temporary-unavailability errors are distinct from out-of-stock; the service performs no write and does not return stale cart data. |
| NFR-1: Cart isolation | Repository reads and updates are scoped by owner key. |
| NFR-2: State consistency | Atomic per-owner update and non-mutating unavailable outcome. |
| NFR-3: Safe checkout state | Unavailable state is explicit and must be enforced by the future checkout boundary. |
| NFR-4: No unstated service targets | No numeric runtime targets are added. |
| NFR-5: Provider failure integrity | Service and catalog contracts prevent stale-data fallbacks and false out-of-stock outcomes. |

## References

- [Requirements](./requirements.md)
- [Jira story](./jira_story.md)
- Jira ticket: [EPMCDMETST-76207](https://jiraeu.epam.com/browse/EPMCDMETST-76207)
