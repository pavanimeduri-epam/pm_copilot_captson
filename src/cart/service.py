"""Application use cases for adding products to and viewing a cart."""

from dataclasses import dataclass

from cart.models import Cart, ProductSnapshot, validate_identifier
from cart.ports import CartRepository, ProductCatalog

SUCCESS_MESSAGE = "Product added to cart successfully."
OUT_OF_STOCK_MESSAGE = "Product is out of stock."


class CatalogContractError(RuntimeError):
    """Raised when the catalog returns data that violates its port contract."""


class RepositoryContractError(RuntimeError):
    """Raised when the repository returns a cart for the wrong owner."""


@dataclass(frozen=True)
class AddToCartResult:
    """Outcome of an add request with its user-facing message."""

    added: bool
    message: str


class CartService:
    """Coordinate cart domain operations with catalog and repository ports."""

    def __init__(
        self,
        catalog: ProductCatalog,
        repository: CartRepository,
    ) -> None:
        self._catalog = catalog
        self._repository = repository

    def add_product(self, owner_id: str, product_id: str) -> AddToCartResult:
        """Add one unit; propagate temporary catalog errors before cart mutation."""
        validate_identifier(owner_id, field_name="owner_id")
        validate_identifier(product_id, field_name="product_id")
        product = self._get_product(product_id)
        if not product.available:
            return AddToCartResult(added=False, message=OUT_OF_STOCK_MESSAGE)

        def add_to_cart(cart: Cart) -> Cart:
            if cart.owner_id != owner_id:
                raise RepositoryContractError(
                    "repository supplied a cart for a different owner"
                )
            return cart.add_product(product)

        updated_cart = self._repository.update_cart(owner_id, add_to_cart)
        if updated_cart.owner_id != owner_id:
            raise RepositoryContractError(
                "repository returned a cart for a different owner"
            )
        return AddToCartResult(added=True, message=SUCCESS_MESSAGE)

    def view_cart(self, owner_id: str) -> Cart:
        """Refresh current catalog data or propagate its temporary outage."""
        validate_identifier(owner_id, field_name="owner_id")
        cart = self._repository.get_cart(owner_id)
        if cart.owner_id != owner_id:
            raise RepositoryContractError(
                "repository returned a cart for a different owner"
            )

        refreshed_cart = cart
        for line in cart.lines:
            product = self._get_product(line.product.product_id)
            refreshed_cart = refreshed_cart.refresh_product(product)
        return refreshed_cart

    def _get_product(self, product_id: str) -> ProductSnapshot:
        product = self._catalog.get_product(product_id)
        if not isinstance(product, ProductSnapshot):
            raise CatalogContractError(
                "catalog must return a ProductSnapshot"
            )
        if product.product_id != product_id:
            raise CatalogContractError(
                "catalog returned a different product identifier"
            )
        return product
