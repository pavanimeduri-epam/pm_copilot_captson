# Requirements: EPMCDMETST-76207 — Add Items to Shopping Cart

## Workflow Metadata

- **Branch:** `EPMCDMETST-76207`
- **Base branch:** `main`

## Source and Scope

- Source: refreshed Jira story [EPMCDMETST-76207](https://jiraeu.epam.com/browse/EPMCDMETST-76207), recorded in [jira_story.md](./jira_story.md).
- The product listing page is the only add-to-cart entry point for this run. The user resolved the discrepancy between the Jira description and AC1 in favor of AC1; product-details-page addition is out of scope.
- Guest and registered users can add products and view the cart.
- Guest-cart persistence and account merge are explicitly deferred and are not requirements for this run.

## Functional Requirements

- **FR-1 — Add an available product:** From the product listing page, a guest or registered user can add an available product to the cart.
- **FR-2 — Add quantity:** Each add action adds one unit. Adding the same product again increments its existing cart-line quantity.
- **FR-3 — Confirm successful add:** After a successful add, display the exact message “Product added to cart successfully.”
- **FR-4 — Reject out-of-stock add:** If a product is out of stock when the user tries to add it, do not add it and display the exact message “Product is out of stock.”
- **FR-5 — View cart details:** The cart displays each item's product name, current catalog price, and quantity.
- **FR-6 — Handle later stock loss:** If a product becomes unavailable after it has been added, keep its cart line, clearly mark it unavailable, and prevent checkout for that item.
- **FR-7 — Guest and registered access:** Both guest and registered users can add products and view their applicable cart. Guest-cart lifetime and merge behavior are deferred.
- **FR-8 — Handle catalog service failure:** If the catalog service is unavailable during add or cart view, do not change stored cart state and surface a distinct temporary catalog error. Do not report the product as out of stock.

## Non-Functional Requirements

- **NFR-1 — Cart isolation:** Cart contents must be scoped to the guest context or authenticated user so one user's items are not exposed to another.
- **NFR-2 — State consistency:** A rejected out-of-stock add must not change cart contents. Successful adds and repeat adds must keep product quantity consistent with the cart view.
- **NFR-3 — Safe checkout state:** An unavailable cart item must be visibly identified and must not be eligible for checkout.
- **NFR-4 — No unstated service targets:** Jira provides no numeric performance or availability targets; none are introduced here.
- **NFR-5 — Provider failure integrity:** A catalog service failure must not result in a successful add, stale-data fallback, or a false out-of-stock result.

## User Clarifications Recorded

- Only the product listing page is in scope for adding items; product-details-page addition is excluded for this run.
- Each add adds one unit, and repeated adds increment the existing product line.
- Guest-cart persistence and account-merge behavior should be ignored for now and covered later.
- The cart shows the current catalog price when viewed.
- If an item becomes out of stock after being added, keep the line, mark it unavailable, and block checkout for that item.
- If the catalog service is unavailable during add or cart view, leave stored cart state unchanged and return a distinct temporary catalog error, not an out-of-stock result.

## Deferred Decisions

- Behavior for a product missing entirely from the catalog is deferred to separate error-handling work; no removal or fallback behavior is approved here.

## Acceptance and Traceability

- **Jira AC1:** FR-1 and FR-2 cover adding products from the listing page.
- **Jira AC2:** FR-3 covers the exact successful-add message.
- **Jira AC3:** FR-4 covers rejecting out-of-stock products and the required message.
- **Jira AC4:** FR-5 covers product name, price, and quantity in the cart.
- FR-8 and NFR-5 reflect the user's clarification about catalog service failures; missing-product handling remains deferred.
- The user clarifications above refine or resolve behavior not fully specified by the Jira acceptance criteria.

## References

- Jira: [EPMCDMETST-76207](https://jiraeu.epam.com/browse/EPMCDMETST-76207)
- Retrieved story: [jira_story.md](./jira_story.md)
