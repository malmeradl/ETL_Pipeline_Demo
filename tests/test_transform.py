import math

import pandas as pd
import pytest

from etl.transform import transform_product, transform_users


def test_transform_product_renames_and_validates_columns():
    """Проверяет, что transform_product правильно переименовывает колонки."""
    raw = pd.DataFrame([{
        "id": 1, "title": "Laptop", "price": 999.99,
        "category": "electronics", "description": "Good laptop"
    }])
    result = transform_product(raw)

    expected_cols = {
        "product_id", "product_name", "product_price",
        "product_category", "product_description"
    }
    assert set(result.columns) == expected_cols



@pytest.mark.parametrize(
    "raw_data,expected_price,should_be_nan",
    [
        # Кейс 1: обычная строка с числом
        (
            [{"id": 1, "title": "Test", "price": "100.50", "category": "A", "description": "B"}],
            100.5,
            False,
        ),
        # Кейс 2: нечисловое значение → должно стать NaN
        (
            [{"id": 2, "title": "Bad", "price": "N/A", "category": "C", "description": "D"}],
            None,
            True,
        ),
        # Кейс 3: пустая строка → тоже NaN
        (
            [{"id": 3, "title": "Empty", "price": "", "category": "E", "description": "F"}],
            None,
            True,
        ),
    ],
)
def test_transform_product_ensures_price_is_float(raw_data, expected_price, should_be_nan):
    """
    Проверяет конвертацию цены на разных типах входных данных.
    Запускается несколько раз благодаря parametrize.
    """
    raw = pd.DataFrame(raw_data)
    result = transform_product(raw)

    # Тип колонки должен быть float
    assert pd.api.types.is_float_dtype(result["product_price"])
    #ожидается либо none, либо число
    if should_be_nan:
        assert math.isnan(result["product_price"].iloc[0])
    else:
        assert result["product_price"].iloc[0] == expected_price



def test_transform_users_unpacks_nested_json_and_maps_values():
    """Проверяет распаковку name/address и корректность маппинга значений."""
    raw = pd.DataFrame([{
        "id": 101,
        "name": {"firstname": "Alice", "lastname": "Smith"},
        "email": "alice@example.com",
        "username": "alisem",
        "address": {"street": "Main St", "city": "Cityville", "zipcode": "12345"}
    }])
    result = transform_users(raw)

    # Колонки появились
    assert "first_name" in result.columns
    assert "last_name" in result.columns
    assert "street" in result.columns
    assert "city" in result.columns

    # Значения попали куда надо
    assert result.loc[0, "first_name"] == "Alice"
    assert result.loc[0, "street"] == "Main St"


def test_transform_users_drops_original_nested_columns():
    """Убеждается, что вложенные колонки name/address удалены, а плоские добавлены."""
    raw = pd.DataFrame([{
        "id": 2,
        "name": {"firstname": "Bob"},
        "email": "bob@test.com",
        "username": "bobby",
        "address": {"city": "Town"}
    }])
    result = transform_users(raw)

    assert "user_email" in result.columns
    assert "user_name" in result.columns
    assert "name" not in result.columns
    assert "address" not in result.columns
