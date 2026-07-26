import logging
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Настройка логирования (лучше вынести в отдельный конфиг, но для учебного проекта ок здесь)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

load_dotenv()

def load_to_postgres(df, table_name: str) -> None:
    """
    Загружает DataFrame в указанную таблицу PostgreSQL.
    
    ВАЖНО: Перед загрузкой таблица полностью очищается.
    Это допустимо ТОЛЬКО для демо/тестов. В продакшене такой подход опасен!
    
    Args:
        df: pandas DataFrame с данными для загрузки
        table_name: имя целевой таблицы в БД
    """
    # Простая валидация имени таблицы: разрешаем только буквы, цифры и подчёркивания
    # Это защита от SQL-инъекций через имя таблицы (хотя параметризовать имя нельзя)
    if not table_name.replace("_", "").isalnum():
        raise ValueError(f"Invalid table name: {table_name}. Allowed: letters, numbers, underscore.")

    conn_str = (
        f"postgresql://"
        f"{os.getenv('POSTGRES_USER')}:"
        f"{os.getenv('POSTGRES_PASSWORD')}@"
        f"{os.getenv('POSTGRES_HOST')}:"
        f"{os.getenv('POSTGRES_PORT')}/"
        f"{os.getenv('POSTGRES_DB')}"
    )

    logger.info(f"Connecting to PostgreSQL to load data into '{table_name}'...")
    engine = create_engine(conn_str)

    with engine.begin() as conn:
        # Очистка целевой таблицы — только для демо!
        logger.warning(f"Deleting all existing rows from table '{table_name}'.")
        conn.execute(text(f"DELETE FROM {table_name}"))

        # Загрузка данных
        # chunksize=1000 помогает при больших объёмах данных
        df.to_sql(
            table_name,
            con=conn,
            if_exists="append",
            index=False,
            chunksize=1000
        )
        logger.info(f"Successfully loaded {len(df)} rows into table '{table_name}'.")
