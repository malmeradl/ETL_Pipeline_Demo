import pandas as pd
import requests

BASE_URL = "https://fakestoreapi.com/"

def _fetch_json(url: str, max_retries: int = 1) -> list:
    """
    Выполняет GET-запрос с ограниченным числом повторных попыток.
    
    Зачем это нужно: API могут временно падать из-за сетевых проблем.
    Одна повторная попытка снижает риск ложных сбоев ETL при кратковременных сбоях.
    
    Args:
        url: адрес запроса
        max_retries: сколько раз попробовать ещё (0 = без повторов, 1 = одна повторная попытка)
    
    Returns:
        Список данных из JSON-ответа
    
    Raises:
        RuntimeError: если все попытки исчерпаны
    """
    last_exc = None
    # Проходим max_retries + 1 раз: 1-я попытка + max_retries повторов
    for attempt in range(max_retries + 1):
        try:
            resp = requests.get(url, timeout=10)  # timeout защищает от зависаний
            resp.raise_for_status()               # ловит 4xx/5xx ошибки
            return resp.json()
        except requests.exceptions.RequestException as e:
            last_exc = e
            if attempt < max_retries:
                continue  # пробуем ещё раз

    # Если дошли сюда — все попытки исчерпаны
    raise RuntimeError(f"Failed to fetch data after {max_retries + 1} attempts") from last_exc


def extract_product() -> pd.DataFrame:
    """
    Извлекает данные о товарах из API.
    
    Допущение: API возвращает список объектов, который можно сразу превратить в DataFrame.
    В реальном проекте нужно валидировать структуру ответа и обрабатывать случаи частичного успеха.
    """
    url = f"{BASE_URL}/products"
    data = _fetch_json(url)
    return pd.DataFrame(data)


def extract_users() -> pd.DataFrame:
    """
    Извлекает данные о пользователях из API.
    
    Допущение: API возвращает список пользователей с полями name и address (вложенные JSON).
    Если структура изменится, трансформация может сломаться — нужна валидация схемы.
    """
    url = f"{BASE_URL}/users"
    data = _fetch_json(url)
    return pd.DataFrame(data)
