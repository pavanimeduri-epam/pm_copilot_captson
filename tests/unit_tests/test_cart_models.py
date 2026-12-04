"""Tests for cart domain models and aggregate operations."""

from decimal import Decimal

import pytest

from cart.models import (
    Cart,
    CartLine,
    ProductSnapshot,
    ProductUnavailableError,
)


def product(
    product_id: str = "sku-1",
    *,
    available: bool = True,
    price: Decimal = Decimal("12.50"),
) -> ProductSnapshot:
    return ProductSnapshot(
        product_id=product_id,
        name=f"Product {product_id}",
        unit_price=price,
        available=available,
    )


def test_repeated_adds_increment_one_existing_line() -> None:
    cart = Cart(owner_id="owner-1")

    cart = cart.add_product(product())
    cart = cart.add_product(product(price=Decimal("13.00")))

    assert len(cart.lines) == 1
    assert cart.lines[0].quantity == 2
    assert cart.lines[0].product.unit_price == Decimal("13.00")


def test_unavailable_product_does_not_change_cart() -> None:
    initial = Cart(owner_id="owner-1", lines=(CartLine(product(), quantity=2),))

    with pytest.raises(ProductUnavailableError):
        initial.add_product(product("sku-2", available=False))

    assert initial.lines == (CartLine(product(), quantity=2),)


@pytest.mark.parametrize(
    ("value", "expected_exception"),
    [
        ("", ValueError),
        ("   ", ValueError),
        (Decimal("-0.01"), ValueError),
        (Decimal("NaN"), ValueError),
        (12.50, TypeError),
    ],
)
def test_product_snapshot_rejects_invalid_id_or_price(
    value: object,
    expected_exception: type[Exception],
) -> None:
    if isinstance(value, str):
        with pytest.raises(expected_exception):
            product(product_id=value)
    else:
        with pytest.raises(expected_exception):
            ProductSnapshot(
                product_id="sku-1",
                name="Product",
                unit_price=value,  # type: ignore[arg-type]
                available=True,
            )


@pytest.mark.parametrize("quantity", [0, -1, True, 1.5])
def test_cart_line_requires_positive_integer_quantity(quantity: object) -> None:
    with pytest.raises(ValueError):
        CartLine(product=product(), quantity=quantity)  # type: ignore[arg-type]


def test_refresh_marks_unavailable_line_ineligible_for_checkout() -> None:
    cart = Cart(owner_id="owner-1", lines=(CartLine(product(), quantity=1),))

    refreshed = cart.refresh_product(product(available=False))

    assert len(refreshed.lines) == 1
    assert refreshed.lines[0].quantity == 1
    assert refreshed.lines[0].product.available is False
    assert refreshed.lines[0].checkout_eligible is False


def test_refresh_accepts_an_unchanged_product_snapshot() -> None:
    initial = Cart(owner_id="owner-1", lines=(CartLine(product(), quantity=1),))

    refreshed = initial.refresh_product(product())

    assert refreshed == initial


def test_cart_rejects_duplicate_product_lines() -> None:
    with pytest.raises(ValueError):
        Cart(
            owner_id="owner-1",
            lines=(CartLine(product(), 1), CartLine(product(), 2)),
        )
