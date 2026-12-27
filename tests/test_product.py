import pytest

from src.product import Product


@pytest.fixture
def product() -> Product:
    """Возвращает товар с заполненными характеристиками."""
    return Product("Samsung Galaxy S23 Ultra", "256GB, Серый цвет, 200MP камера", 180000.0, 5)


def test_product_init(product: Product) -> None:
    """Проверяет корректность инициализации всех атрибутов товара."""
    assert product.name == "Samsung Galaxy S23 Ultra"
    assert product.description == "256GB, Серый цвет, 200MP камера"
    assert product.price == 180000.0
    assert product.quantity == 5


def test_product_attributes_are_independent() -> None:
    """Проверяет, что у разных товаров собственные значения атрибутов."""
    first = Product("Iphone 15", "512GB, Gray space", 210000.0, 8)
    second = Product("Xiaomi Redmi Note 11", "1024GB, Синий", 31000.0, 14)

    assert first.name != second.name
    assert first.price != second.price
    assert second.quantity == 14
