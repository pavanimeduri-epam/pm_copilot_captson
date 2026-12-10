"""Tests for cart application service behavior."""

from concurrent.futures import ThreadPoolExecutor
from collections.abc import Callable
from decimal import Decimal
from threading import Lock

import pytest

from cart.models import Cart, CartLine, ProductSnapshot
from cart.ports import CatalogUnavailableError, ProductCatalog
from cart.service import (
    OUT_OF_STOCK_MESSAGE,
    SUCCESS_MESSAGE,
    CartService,
    CatalogContractError,
)


class InMemoryCatalog:
    """Simple catalog test double."""

    def __init__(self, products: dict[str, ProductSnapshot]) -> None:
        self.products = products

    def get_product(self, product_id: str) -> ProductSnapshot:
        return self.products[product_id]


class UnavailableCatalog:
    """Catalog test double that reports a temporary provider outage."""

    def get_product(self, product_id: str) -> ProductSnapshot:
        raise CatalogUnavailableError(
            f"catalog temporarily unavailable for {product_id}"
        )


class InMemoryCartRepository:
    """Thread-safe repository test double with atomic owner updates."""

    def __init__(self) -> None:
        self._carts: dict[str, Cart] = {}
        self._lock = Lock()
        self.update_count = 0

    def get_cart(self, owner_id: str) -> Cart:
        with self._lock:
            return self._carts.get(owner_id, Cart(owner_id=owner_id))

    def update_cart(
        self,
        owner_id: str,
        update: Callable[[Cart], Cart],
    ) -> Cart:
        with self._lock:
            current = self._carts.get(owner_id, Cart(owner_id=owner_id))
            updated = update(current)
            if updated.owner_id != owner_id:
                raise ValueError("test repository received a mismatched owner")
            self._carts[owner_id] = updated
            self.update_count += 1
            return updated

    def seed(self, cart: Cart) -> None:
        with self._lock:
            self._carts[cart.owner_id] = cart


def snapshot(
    *,
    product_id: str = "sku-1",
    name: str = "Widget",
    price: Decimal = Decimal("10.00"),
    available: bool = True,
) -> ProductSnapshot:
    return ProductSnapshot(
        product_id=product_id,
        name=name,
        unit_price=price,
        available=available,
    )


def service_for(
    catalog: ProductCatalog,
    repository: InMemoryCartRepository,
) -> CartService:
    return CartService(catalog=catalog, repository=repository)


def test_add_product_returns_exact_success_message() -> None:
    repository = InMemoryCartRepository()
    service = service_for(InMemoryCatalog({"sku-1": snapshot()}), repository)

    result = service.add_product("owner-1", "sku-1")

    assert result.added is True
    assert result.message == SUCCESS_MESSAGE
    assert repository.get_cart("owner-1").lines[0].quantity == 1


def test_out_of_stock_add_returns_message_without_repository_update() -> None:
    repository = InMemoryCartRepository()
    initial_cart = Cart(
        owner_id="owner-1",
        lines=(CartLine(snapshot(), quantity=2),),
    )
    repository.seed(initial_cart)
    service = service_for(
        InMemoryCatalog({"sku-1": snapshot(available=False)}),
        repository,
    )

    result = service.add_product("owner-1", "sku-1")

    assert result.added is False
    assert result.message == OUT_OF_STOCK_MESSAGE
    assert repository.update_count == 0
    assert repository.get_cart("owner-1") == initial_cart


def test_view_cart_refreshes_name_and_current_price() -> None:
    repository = InMemoryCartRepository()
    repository.seed(
        Cart(
            owner_id="owner-1",
            lines=(CartLine(snapshot(price=Decimal("8.00")), quantity=2),),
        )
    )
    service = service_for(
        InMemoryCatalog(
            {"sku-1": snapshot(name="Updated Widget", price=Decimal("9.25"))}
        ),
        repository,
    )

    cart = service.view_cart("owner-1")

    assert cart.lines[0].product.name == "Updated Widget"
    assert cart.lines[0].product.unit_price == Decimal("9.25")
    assert cart.lines[0].quantity == 2


def test_view_cart_retains_item_that_becomes_unavailable() -> None:
    repository = InMemoryCartRepository()
    repository.seed(
        Cart(owner_id="owner-1", lines=(CartLine(snapshot(), quantity=1),))
    )
    service = service_for(
        InMemoryCatalog({"sku-1": snapshot(available=False)}),
        repository,
    )

    cart = service.view_cart("owner-1")

    assert len(cart.lines) == 1
    assert cart.lines[0].product.available is False
    assert cart.lines[0].checkout_eligible is False


def test_catalog_failure_is_not_converted_to_out_of_stock() -> None:
    repository = InMemoryCartRepository()
    service = service_for(InMemoryCatalog({}), repository)

    with pytest.raises(KeyError):
        service.add_product("owner-1", "missing")

    assert repository.update_count == 0


def test_temporary_catalog_error_does_not_mutate_cart_on_add() -> None:
    repository = InMemoryCartRepository()
    initial_cart = Cart(
        owner_id="owner-1",
        lines=(CartLine(snapshot(), quantity=2),),
    )
    repository.seed(initial_cart)
    service = service_for(UnavailableCatalog(), repository)

    with pytest.raises(CatalogUnavailableError, match="temporarily unavailable"):
        service.add_product("owner-1", "sku-1")

    assert repository.update_count == 0
    assert repository.get_cart("owner-1") == initial_cart


def test_temporary_catalog_error_does_not_mutate_cart_on_view() -> None:
    repository = InMemoryCartRepository()
    initial_cart = Cart(
        owner_id="owner-1",
        lines=(CartLine(snapshot(), quantity=2),),
    )
    repository.seed(initial_cart)
    service = service_for(UnavailableCatalog(), repository)

    with pytest.raises(CatalogUnavailableError, match="temporarily unavailable"):
        service.view_cart("owner-1")

    assert repository.get_cart("owner-1") == initial_cart


def test_catalog_mismatched_product_id_is_rejected() -> None:
    repository = InMemoryCartRepository()
    service = service_for(
        InMemoryCatalog({"sku-1": snapshot(product_id="sku-2")}),
        repository,
    )

    with pytest.raises(CatalogContractError):
        service.add_product("owner-1", "sku-1")

    assert repository.update_count == 0


def test_carts_are_isolated_by_owner() -> None:
    repository = InMemoryCartRepository()
    service = service_for(InMemoryCatalog({"sku-1": snapshot()}), repository)
    service.add_product("owner-1", "sku-1")

    other_owner_cart = service.view_cart("owner-2")

    assert other_owner_cart.lines == ()


def test_concurrent_adds_do_not_lose_quantity_updates() -> None:
    repository = InMemoryCartRepository()
    service = service_for(InMemoryCatalog({"sku-1": snapshot()}), repository)

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(
            executor.map(
                lambda _: service.add_product("owner-1", "sku-1"),
                range(40),
            )
        )

    cart = repository.get_cart("owner-1")
    assert all(result.added for result in results)
    assert len(cart.lines) == 1
    assert cart.lines[0].quantity == 40
