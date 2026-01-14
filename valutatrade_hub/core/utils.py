"""
Утилиты для работы с файлами и данными.
"""

import json
from datetime import datetime
from typing import Any, Dict, Optional


def load_data(filename: str) -> Any:
    """
    Загрузка данных из JSON файла.

    Args:
        filename: Имя файла

    Returns:
        Данные из файла
    """
    try:
        with open(f"data/{filename}", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        # Возвращаем пустые данные по умолчанию
        if filename == "rates.json":
            return {}
        return []


def save_data(filename: str, data: Any) -> bool:
    """
    Сохранение данных в JSON файл.

    Args:
        filename: Имя файла
        data: Данные для сохранения

    Returns:
        True если успешно
    """
    try:
        with open(f"data/{filename}", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False


def format_currency_amount(amount: float, currency: str) -> str:
    """
    Форматирование суммы валюты.

    Args:
        amount: Сумма
        currency: Код валюты

    Returns:
        Отформатированная строка
    """
    return f"{amount:.2f} {currency}"


def get_current_time() -> str:
    """
    Получение текущего времени в строковом формате.

    Returns:
        Строка с текущим временем
    """
    return datetime.now().isoformat()


def validate_currency_code(code: str) -> bool:
    """
    Проверка кода валюты.

    Args:
        code: Код валюты

    Returns:
        True если код валиден
    """
    # Простая проверка: код должен состоять из 3 букв
    return len(code) == 3 and code.isalpha()


def calculate_total_value(portfolio: Dict, base_currency: str = "USD") -> float:
    """
    Расчет общей стоимости портфеля в базовой валюте.

    Args:
        portfolio: Данные портфеля
        base_currency: Базовая валюта

    Returns:
        Общая стоимость
    """
    # Загрузка курсов
    rates_data = load_data("rates.json")
    total_value = 0.0

    # Расчет стоимости каждого кошелька
    for currency, wallet_data in portfolio.get("wallets", {}).items():
        balance = wallet_data.get("balance", 0.0)

        if currency == base_currency:
            total_value += balance
        else:
            rate = get_exchange_rate_from_data(rates_data, currency, base_currency)
            if rate:
                total_value += balance * rate

    return total_value


def get_exchange_rate_from_data(
    rates_data: Dict, from_currency: str, to_currency: str
) -> Optional[float]:
    """
    Получение курса обмена из данных.

    Args:
        rates_data: Данные курсов
        from_currency: Исходная валюта
        to_currency: Целевая валюта

    Returns:
        Курс обмена или None
    """
    # Проверка наличия прямого курса
    key = f"{from_currency}_{to_currency}"
    if key in rates_data:
        return rates_data[key].get("rate")

    # Проверка наличия обратного курса
    reverse_key = f"{to_currency}_{from_currency}"
    if reverse_key in rates_data:
        return 1.0 / rates_data[reverse_key].get("rate")

    return None
