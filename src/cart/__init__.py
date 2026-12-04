"""Framework-independent shopping cart core."""

from cart.models import (
    Cart,
    CartLine,
    ProductSnapshot,
    ProductUnavailableError,
)
from cart.ports import CartRepository, CatalogUnavailableError, ProductCatalog
from cart.service import (
    AddToCartResult,
    CartService,
    CatalogContractError,
    RepositoryContractError,
)

__all__ = [
    "AddToCartResult",
    "Cart",
    "CartLine",
    "CartRepository",
    "CartService",
    "CatalogContractError",
    "CatalogUnavailableError",
    "ProductCatalog",
    "ProductSnapshot",
    "ProductUnavailableError",
    "RepositoryContractError",
]
