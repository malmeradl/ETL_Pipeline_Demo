import logging

from etl.extract import extract_product, extract_users
from etl.load import load_to_postgres
from etl.transform import transform_product, transform_users

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_pipeline() -> bool:
    """
    Запускает полный ETL-пайплайн: Extract → Transform → Load.
    Возвращает True при успехе, False при ошибке.
    """
    try:
        logger.info('Starting ETL pipeline...')

        # Этап 1: Извлечение
        logger.info('Extracting data from API...')
        product_df = extract_product()
        user_df = extract_users()
        
        if product_df.empty or user_df.empty:
            logger.warning('One of the DataFrames is empty. Check API connection.')
            # Здесь можно решить: прервать пайплайн или продолжить с пустыми данными
            # return False 

        logger.info(f'Extracted: {len(product_df)} products, {len(user_df)} users.')

        # Этап 2: Трансформация
        logger.info('Transforming data...')
        product_df = transform_product(product_df)
        user_df = transform_users(user_df)
        logger.info(f'Transformed: {len(product_df)} products, {len(user_df)} users.')

        # Этап 3: Загрузка
        logger.info('Loading data to PostgreSQL...')
        
        load_to_postgres(product_df, 'products')
        logger.info('Products loaded successfully.')
        
        load_to_postgres(user_df, 'users')
        logger.info('Users loaded successfully.')

        logger.info('ETL pipeline completed successfully.')
        return True

    except Exception:
        # logger.exception() автоматически берёт текущий exception из контекста
        # и добавляет полный traceback. Передавать сам объект e не нужно.
        logger.exception('ETL pipeline failed unexpectedly')
        return False


if __name__ == '__main__':
    run_pipeline()
