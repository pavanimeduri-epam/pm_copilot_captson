"""Immutable shopping cart domain models."""

from dataclasses import dataclass, replace
from decimal import Decimal


def validate_identifier(value: str, *, field_name: str) -> str:
    """Validate a non-empty identifier and return it unchanged."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")
    if not value.strip():
        raise ValueError(f"{field_name} must not be empty")
    return value


@dataclass(frozen=True)
class ProductSnapshot:
    """Product data returned by a catalog at a point in time."""

    product_id: str
    name: str
    unit_price: Decimal
    available: bool

    def __post_init__(self) -> None:
        validate_identifier(self.product_id, field_name="product_id")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("name must not be empty")
        if not isinstance(self.unit_price, Decimal):
            raise TypeError("unit_price must be a Decimal")
        if not self.unit_price.is_finite() or self.unit_price < 0:
            raise ValueError("unit_price must be finite and non-negative")
        if not isinstance(self.available, bool):
            raise TypeError("available must be a bool")


class ProductUnavailableError(ValueError):
    """Raised when domain logic is asked to add an unavailable product."""

    def __init__(self, product_id: str) -> None:
        self.product_id = product_id
        super().__init__(f"Product {product_id!r} is unavailable")


@dataclass(frozen=True)
class CartLine:
    """A product snapshot and its positive quantity in a cart."""

    product: ProductSnapshot
    quantity: int

    def __post_init__(self) -> None:
        if not isinstance(self.product, ProductSnapshot):
            raise TypeError("product must be a ProductSnapshot")
        if type(self.quantity) is not int or self.quantity < 1:
            raise ValueError("quantity must be a positive integer")

    @property
    def checkout_eligible(self) -> bool:
        """Return whether the current product state permits checkout."""
        return self.product.available

    def with_product(self, product: ProductSnapshot) -> "CartLine":
        """Return this line refreshed with a matching product snapshot."""
        if product.product_id != self.product.product_id:
            raise ValueError("product snapshot identifier does not match cart line")
        return replace(self, product=product)


@dataclass(frozen=True)
class Cart:
    """An immutable cart containing at most one line per product."""

    owner_id: str
    lines: tuple[CartLine, ...] = ()

    def __post_init__(self) -> None:
        validate_identifier(self.owner_id, field_name="owner_id")
        if not isinstance(self.lines, tuple):
            raise TypeError("lines must be a tuple")
        if any(not isinstance(line, CartLine) for line in self.lines):
            raise TypeError("lines must contain CartLine values")
        product_ids = [line.product.product_id for line in self.lines]
        if len(product_ids) != len(set(product_ids)):
            raise ValueError("cart must contain at most one line per product")

    def add_product(self, product: ProductSnapshot) -> "Cart":
        """Return a cart with one available product unit added."""
        if not isinstance(product, ProductSnapshot):
            raise TypeError("product must be a ProductSnapshot")
        if not product.available:
            raise ProductUnavailableError(product.product_id)

        updated_lines: list[CartLine] = []
        found = False
        for line in self.lines:
            if line.product.product_id == product.product_id:
                updated_lines.append(
                    CartLine(product=product, quantity=line.quantity + 1)
                )
                found = True
            else:
                updated_lines.append(line)
        if not found:
            updated_lines.append(CartLine(product=product, quantity=1))
        return Cart(owner_id=self.owner_id, lines=tuple(updated_lines))

    def refresh_product(self, product: ProductSnapshot) -> "Cart":
        """Return a cart with a matching line refreshed from the catalog."""
        if not isinstance(product, ProductSnapshot):
            raise TypeError("product must be a ProductSnapshot")
        found = False
        updated_lines: list[CartLine] = []
        for line in self.lines:
            if line.product.product_id == product.product_id:
                updated_lines.append(line.with_product(product))
                found = True
            else:
                updated_lines.append(line)
        if not found:
            raise ValueError("product is not present in the cart")
        return Cart(owner_id=self.owner_id, lines=tuple(updated_lines))
