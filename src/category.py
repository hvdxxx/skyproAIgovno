"""Класс категории товаров для учебного интернет-магазина."""

from src.product import Product


class Category:
    """Описывает категорию товаров и ведет общие счетчики категорий и товаров."""

    name: str
    description: str
    products: list[Product]
    category_count: int = 0
    product_count: int = 0

    def __init__(self, name: str, description: str, products: list[Product]) -> None:
        """Инициализирует категорию и обновляет общие счетчики.

        Args:
            name: Название категории.
            description: Описание категории.
            products: Список товаров категории.
        """
        self.name = name
        self.description = description
        self.products = products
        Category.category_count += 1
        Category.product_count += len(products)
