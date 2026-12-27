from collections.abc import Generator

import pytest

from src.category import Category
from src.product import Product


@pytest.fixture(autouse=True)
def reset_category_counters() -> Generator[None, None, None]:
    """Сбрасывает общие счетчики категорий перед каждым тестом и возвращает исходные значения."""
    category_count = Category.category_count
    product_count = Category.product_count
    Category.category_count = 0
    Category.product_count = 0
    yield
    Category.category_count = category_count
    Category.product_count = product_count


@pytest.fixture
def product1() -> Product:
    """Возвращает первый товар для тестовой категории."""
    return Product("Samsung Galaxy S23 Ultra", "256GB, Серый цвет, 200MP камера", 180000.0, 5)


@pytest.fixture
def product2() -> Product:
    """Возвращает второй товар для тестовой категории."""
    return Product("Iphone 15", "512GB, Gray space", 210000.0, 8)


@pytest.fixture
def category(product1: Product, product2: Product) -> Category:
    """Возвращает категорию с двумя товарами."""
    return Category(
        "Смартфоны",
        "Смартфоны, как средство не только коммуникации, но и получения дополнительных функций для удобства жизни",
        [product1, product2],
    )


def test_category_init(category: Category, product1: Product, product2: Product) -> None:
    """Проверяет корректность инициализации атрибутов категории."""
    assert category.name == "Смартфоны"
    assert category.description == (
        "Смартфоны, как средство не только коммуникации, но и получения дополнительных функций для удобства жизни"
    )
    assert category.products == [product1, product2]
    assert len(category.products) == 2
    assert all(isinstance(product, Product) for product in category.products)


def test_counters_start_at_zero() -> None:
    """Проверяет начальные значения счетчиков категорий и товаров."""
    assert Category.category_count == 0
    assert Category.product_count == 0


def test_category_count_product_count_after_init(category: Category) -> None:
    """Проверяет, что создание категории увеличивает оба счетчика."""
    assert category.category_count == 1
    assert category.product_count == 2
    assert Category.category_count == 1
    assert Category.product_count == 2


def test_counts_for_several_categories(product1: Product, product2: Product) -> None:
    """Проверяет подсчет категорий и товаров при создании нескольких категорий."""
    first = Category("Смартфоны", "Мобильные телефоны", [product1, product2])
    tv = Product("55\" QLED 4K", "Фоновая подсветка", 123000.0, 7)
    second = Category("Телевизоры", "Телевизоры и приставки", [tv])

    assert first.category_count == 2
    assert second.category_count == 2
    assert Category.category_count == 2
    assert first.product_count == 3
    assert Category.product_count == 3


def test_category_with_empty_products() -> None:
    """Проверяет категорию без товаров: категория считается, товары нет."""
    category = Category("Аксессуары", "Пока пустая категория", [])

    assert category.products == []
    assert Category.category_count == 1
    assert Category.product_count == 0
