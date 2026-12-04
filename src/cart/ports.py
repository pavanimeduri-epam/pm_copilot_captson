"""Typed boundaries for catalog and cart storage integrations."""

from collections.abc import Callable
from typing import Protocol

from cart.models import Cart, ProductSnapshot


class CatalogUnavailableError(RuntimeError):
    """Signal a temporary catalog outage without implying product unavailability."""


class ProductCatalog(Protocol):
    """Provide current product data and preserve typed temporary failures."""

    def get_product(self, product_id: str) -> ProductSnapshot:
        """Return a current snapshot or raise CatalogUnavailableError."""
        ...


class CartRepository(Protocol):
    """Read carts and atomically update one owner's cart at a time."""

    def get_cart(self, owner_id: str) -> Cart:
        """Return the owner's cart, or an empty cart when none exists."""
        ...

    def update_cart(
        self,
        owner_id: str,
        update: Callable[[Cart], Cart],
    ) -> Cart:
        """Atomically apply an update to the owner's current cart."""
        ...
