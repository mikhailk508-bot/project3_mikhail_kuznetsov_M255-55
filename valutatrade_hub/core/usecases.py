"""
Бизнес-логика приложения: регистрация, аутентификация, операции с портфелем.
"""

import hashlib
import secrets
from typing import Optional, Tuple

from .models import Portfolio, User
from .utils import load_data, save_data


def hash_password(password: str, salt: str) -> str:
    """
    Хэширование пароля с использованием соли.

    Args:
        password: Пароль
        salt: Соль

    Returns:
        Хэш пароля
    """
    return hashlib.sha256((password + salt).encode()).hexdigest()


def register_user(username: str, password: str) -> Tuple[bool, str]:
    """
    Регистрация нового пользователя.

    Args:
        username: Имя пользователя
        password: Пароль

    Returns:
        Кортеж (успех, сообщение)
    """
    users_data = load_data("users.json")

    # Проверка существования пользователя
    for user_data in users_data:
        if user_data["username"] == username:
            return False, "Пользователь с таким именем уже существует"

    # Генерация соли и хэширование пароля
    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    # Создание нового пользователя
    user_id = len(users_data) + 1
    new_user = User(user_id, username, password_hash, salt)

    # Сохранение пользователя
    users_data.append(new_user.to_dict())
    save_data("users.json", users_data)

    # Создание портфеля для пользователя
    portfolio = Portfolio(user_id)
    portfolio.add_currency("USD", 10000.0)  # Стартовый баланс

    portfolios_data = load_data("portfolios.json")
    portfolios_data.append(portfolio.to_dict())
    save_data("portfolios.json", portfolios_data)

    return True, "Регистрация успешна! Вам начислен стартовый бонус: 10000 USD"


def authenticate_user(username: str, password: str) -> Tuple[bool, Optional[User], str]:
    """
    Аутентификация пользователя.

    Args:
        username: Имя пользователя
        password: Пароль

    Returns:
        Кортеж (успех, объект User, сообщение)
    """
    users_data = load_data("users.json")

    for user_data in users_data:
        if user_data["username"] == username:
            # Проверка пароля
            salt = user_data["salt"]
            password_hash = hash_password(password, salt)

            if password_hash == user_data["password_hash"]:
                user = User.from_dict(user_data)
                return True, user, "Аутентификация успешна"

            return False, None, "Неверный пароль"

    return False, None, "Пользователь не найден"


def get_user_portfolio(user_id: int) -> Optional[Portfolio]:
    """
    Получение портфеля пользователя.

    Args:
        user_id: ID пользователя

    Returns:
        Объект Portfolio или None
    """
    portfolios_data = load_data("portfolios.json")

    for portfolio_data in portfolios_data:
        if portfolio_data["user_id"] == user_id:
            return Portfolio.from_dict(portfolio_data)

    return None


def update_portfolio(portfolio: Portfolio) -> bool:
    """
    Обновление портфеля пользователя.

    Args:
        portfolio: Объект Portfolio

    Returns:
        True если успешно
    """
    portfolios_data = load_data("portfolios.json")

    # Поиск и замена портфеля
    for i, portfolio_data in enumerate(portfolios_data):
        if portfolio_data["user_id"] == portfolio.user_id:
            portfolios_data[i] = portfolio.to_dict()
            save_data("portfolios.json", portfolios_data)
            return True

    # Если портфель не найден, добавляем новый
    portfolios_data.append(portfolio.to_dict())
    save_data("portfolios.json", portfolios_data)
    return True


def get_exchange_rate(from_currency: str, to_currency: str) -> Optional[float]:
    """
    Получение курса обмена валют.

    Args:
        from_currency: Исходная валюта
        to_currency: Целевая валюта

    Returns:
        Курс обмена или None
    """
    rates_data = load_data("rates.json")

    # Проверка наличия прямого курса
    key = f"{from_currency}_{to_currency}"
    if key in rates_data:
        return rates_data[key]["rate"]

    # Проверка наличия обратного курса
    reverse_key = f"{to_currency}_{from_currency}"
    if reverse_key in rates_data:
        return 1.0 / rates_data[reverse_key]["rate"]

    # Если оба курса USD доступны, можно рассчитать через USD
    if from_currency != "USD" and to_currency != "USD":
        usd_from = get_exchange_rate(from_currency, "USD")
        usd_to = get_exchange_rate("USD", to_currency)

        if usd_from and usd_to:
            return usd_from * usd_to

    return None


def buy_currency(
    user_id: int, from_currency: str, to_currency: str, amount: float
) -> Tuple[bool, str]:
    """
    Покупка валюты.

    Args:
        user_id: ID пользователя
        from_currency: Продаваемая валюта
        to_currency: Покупаемая валюта
        amount: Количество продаваемой валюты

    Returns:
        Кортеж (успех, сообщение)
    """
    # Получение портфеля
    portfolio = get_user_portfolio(user_id)
    if not portfolio:
        return False, "Портфель не найден"

    # Получение курса
    rate = get_exchange_rate(from_currency, to_currency)
    if not rate:
        return False, f"Курс {from_currency}/{to_currency} не найден"

    # Проверка наличия достаточного баланса
    from_wallet = portfolio.get_wallet(from_currency)
    if not from_wallet or from_wallet.balance < amount:
        return False, f"Недостаточно средств в валюте {from_currency}"

    # Расчет получаемой суммы
    received_amount = amount * rate

    # Получение или создание целевого кошелька
    to_wallet = portfolio.get_wallet(to_currency)
    if not to_wallet:
        portfolio.add_currency(to_currency, 0.0)
        to_wallet = portfolio.get_wallet(to_currency)

    # Выполнение операции
    if from_wallet.withdraw(amount):
        to_wallet.deposit(received_amount)
        update_portfolio(portfolio)
        return (
            True,
            f"Успешно! Куплено {received_amount:.2f} {to_currency} "
            f"за {amount:.2f} {from_currency} (курс: {rate:.4f})",
        )

    return False, "Ошибка при снятии средств"


def sell_currency(
    user_id: int, from_currency: str, to_currency: str, amount: float
) -> Tuple[bool, str]:
    """
    Продажа валюты. Фактически это покупка другой валюты.

    Args:
        user_id: ID пользователя
        from_currency: Продаваемая валюта
        to_currency: Покупаемая валюта
        amount: Количество продаваемой валюты

    Returns:
        Кортеж (успех, сообщение)
    """
    # Продажа - это покупка другой валюты
    return buy_currency(user_id, from_currency, to_currency, amount)


def add_funds(user_id: int, currency: str, amount: float) -> Tuple[bool, str]:
    """
    Пополнение баланса.

    Args:
        user_id: ID пользователя
        currency: Валюта
        amount: Сумма

    Returns:
        Кортеж (успех, сообщение)
    """
    portfolio = get_user_portfolio(user_id)
    if not portfolio:
        return False, "Портфель не найден"

    wallet = portfolio.get_wallet(currency)
    if not wallet:
        portfolio.add_currency(currency, amount)
    else:
        wallet.deposit(amount)

    update_portfolio(portfolio)
    return True, f"Баланс пополнен на {amount} {currency}"
