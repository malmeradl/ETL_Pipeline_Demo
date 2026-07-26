import pandas as pd


def transform_product(product_df: pd.DataFrame) -> pd.DataFrame:
    """
    Трансформирует сырые данные о товарах под схему БД.
    - Переименовывает колонки в стиле snake_case.
    - Оставляет только нужные колонки.
    - Приводит цену к float(совместимостим с DECIMAL в Postgres).
    """
    df = product_df.copy()

    df = df.rename(
        columns={
            "id": "product_id",
            "title": "product_name",
            "price": "product_price",
            "category": "product_category", 
            "description": "product_description",
        }
    )

    # Выбираем только нужные колонки, чтобы не тянуть лишнее 
    df = df[
        [
            "product_id",
            "product_name",
            "product_price",
            "product_category",
            "product_description",
        ]
    ]

    # Приводим цену к числу: нечисловые значения станут NaN
    df["product_price"] = pd.to_numeric(df["product_price"], errors="coerce")

    return df


def transform_users(user_df: pd.DataFrame) -> pd.DataFrame:
    """
    Распаковывает вложенные JSON (name, address) в плоские колонки.
    
    Почему безопасно: используем .get() вместо прямого доступа по ключу,
    чтобы не получить KeyError, если поле отсутствует.
    """
    df = user_df.copy()

    def safe_get(d, key, default=None):
        """Возвращает d[key], если d — dict и ключ есть, иначе default."""
        if isinstance(d, dict):
            return d.get(key, default)
        return default

    # Распаковываем name
    df["first_name"] = df["name"].apply(lambda x: safe_get(x, "firstname"))
    df["last_name"] = df["name"].apply(lambda x: safe_get(x, "lastname"))

    # Распаковываем address
    df["street"] = df["address"].apply(lambda x: safe_get(x, "street"))
    df["city"] = df["address"].apply(lambda x: safe_get(x, "city"))
    df["zipcode"] = df["address"].apply(lambda x: safe_get(x, "zipcode"))

    df = df.rename(columns={
        "id": "user_id",
        "email": "user_email",
        "username": "user_name",
    })

    needed_cols = [
        "user_id",
        "user_email",
        "user_name",
        "first_name",
        "last_name",
        "street",
        "city",
        "zipcode",
    ]
    df = df[needed_cols]

    return df