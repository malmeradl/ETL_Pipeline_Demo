import os

import pandas as pd
import pytest
from sqlalchemy import create_engine, text

from etl.load import load_to_postgres


def test_load_rejects_invalid_table_name():
    """
    Тест безопасности: проверка, что функция отклоняет потенциально опасные имена таблиц.
    Проверяем только тип ошибки (ValueError), чтобы тест был устойчивым к правкам текста.
    """
    df = pd.DataFrame([{"product_id": 1, "product_name": "Test"}])
    # Атакующая строка
    bad_table_name = "products; DROP TABLE users --"

    with pytest.raises(ValueError):
        load_to_postgres(df, bad_table_name)


@pytest.mark.integration
def test_load_inserts_rows_into_postgres():
    """
    Интеграционный тест: реально загружает данные и проверяет их наличие в БД.
    Требует поднятого Docker-контейнера.
    """
    conn_str = (
        f"postgresql://"
        f"{os.getenv('POSTGRES_USER')}:"
        f"{os.getenv('POSTGRES_PASSWORD')}@"
        f"{os.getenv('POSTGRES_HOST')}:"
        f"{os.getenv('POSTGRES_PORT')}/"
        f"{os.getenv('POSTGRES_DB')}"
    )
    engine = create_engine(conn_str)
    table_name = "products_test_integration"

    # Создаем тестовую таблицу
    with engine.begin() as conn:
        conn.execute(text(f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                product_id INT PRIMARY KEY,
                product_name VARCHAR(255),
                product_price NUMERIC(10, 2),
                product_category VARCHAR(100),
                product_description TEXT
            )
        """))

    df = pd.DataFrame([{
        "product_id": 999,
        "product_name": "Integration Test Product",
        "product_price": 123.45,
        "product_category": "testing",
        "product_description": "This row was inserted by pytest"
    }])

    load_to_postgres(df, table_name)

    # Проверяем, что строка реально появилась
    with engine.connect() as conn:
        count = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
        assert count == 1, f"Ожидалась 1 строка, но в таблице {count}"

    # Очистка: удаляем тестовую таблицу после теста
    with engine.begin() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {table_name}"))
