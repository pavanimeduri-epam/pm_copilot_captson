# Jira Story: EPMCDMETST-76207 — Add Items to Shopping Cart

## Issue Details

- **Issue key:** EPMCDMETST-76207
- **Issue type:** Story
- **Status:** Open
- **Priority:** Low
- **Reporter:** Pavani Meduri
- **Assignee:** Unassigned
- **Jira:** [EPMCDMETST-76207](https://jiraeu.epam.com/browse/EPMCDMETST-76207)

## Summary

Add Items to Shopping Cart

## Description

As a registered or guest user, I want to add products to my shopping cart so that I can review the selected items and proceed with the checkout process.

The application should allow users to add products to the cart from the product listing page and product details page.

## Acceptance Criteria

### AC1: Successfully add a product

- **Given** the user is viewing the product listing page.
- **When** the user clicks the Add to Cart button for a product.
- **Then** the product is added to the shopping cart.

### AC2: Display a success message

- **Given** the user clicks the Add to Cart button.
- **When** the product is successfully added.
- **Then** the application displays “Product added to cart successfully.”

### AC3: Prevent adding unavailable products

- **Given** a product is out of stock.
- **When** the user clicks the Add to Cart button.
- **Then** the product is not added to the cart.
- The application displays “Product is out of stock.”

### AC4: View cart items

- **Given** the user has added a product to the cart.
- **When** the user opens the shopping cart.
- **Then** the added product name, price, and quantity are displayed.

## Source

- Jira ticket details retrieved through the configured Jira MCP connection.
- [EPMCDMETST-76207](https://jiraeu.epam.com/browse/EPMCDMETST-76207)
