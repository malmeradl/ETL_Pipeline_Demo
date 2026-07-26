import pandas as pd

from etl.extract import extract_product, extract_users


def test_extract_product_returns_valid_data():
    """
    Проверяет, что extract_product возвращает валидный DataFrame:
      - тип DataFrame,
      - не пустой,
      - содержит ожидаемые колонки.
    """
    df = extract_product()

    assert isinstance(df, pd.DataFrame), "Результат должен быть DataFrame"
    assert not df.empty, "API вернул пустой датасет"

    required_cols = {"id", "title", "price", "category", "description"}
    missing = required_cols - set(df.columns)
    assert missing == set(), f"Отсутствуют колонки в ответе API: {missing}"


def test_extract_users_returns_valid_data():
    """
    Проверяет, что extract_users возвращает валидный DataFrame:
      - тип DataFrame,
      - не пустой,
      - содержит колонки name и address (критичны для трансформации).
    """
    df = extract_users()

    assert isinstance(df, pd.DataFrame), "Результат должен быть DataFrame"
    assert not df.empty, "API вернул пустой датасет"

    assert "name" in df.columns, "Отсутствует колонка 'name'"
    assert "address" in df.columns, "Отсутствует колонка 'address'"
