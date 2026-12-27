"""Загрузка категорий и товаров учебного интернет-магазина из JSON-файла."""

import json
from pathlib import Path
from typing import Any

from src.category import Category
from src.product import Product


def load_categories_from_json(file_path: str | Path) -> list[Category]:
    """Читает JSON с категориями и товарами и создает объекты классов.

    Args:
        file_path: Путь к JSON-файлу со списком категорий и товаров.

    Returns:
        Список созданных категорий. Если файл не найден, содержит
        некорректный JSON или данные не являются списком, возвращается
        пустой список. Некорректные элементы списка пропускаются.
    """
    try:
        with open(file_path, encoding="utf-8") as file:
            data: Any = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

    if not isinstance(data, list):
        return []

    categories: list[Category] = []
    for category_data in data:
        if not isinstance(category_data, dict):
            continue
        products_data = category_data.get("products", [])
        if not isinstance(products_data, list):
            continue

        products: list[Product] = []
        for product_data in products_data:
            if not isinstance(product_data, dict):
                continue
            products.append(
                Product(
                    name=str(product_data["name"]),
                    description=str(product_data["description"]),
                    price=float(product_data["price"]),
                    quantity=int(product_data["quantity"]),
                )
            )

        categories.append(
            Category(
                name=str(category_data["name"]),
                description=str(category_data["description"]),
                products=products,
            )
        )
    return categories
