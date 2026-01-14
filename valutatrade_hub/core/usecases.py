"""
Бизнес-логика приложения: регистрация, аутентификация, операции с портфелем.
"""

import hashlib
import secrets
from typing import Optional, Tuple

from ..decorators import log_domain_action
from .currencies import get_currency
from .exceptions import (
    InvalidAmountError,
)
from .models import Portfolio, User
from .utils import load_data, save_data


def hash_password(password: str, salt: str) -> str:
    """Хэширует пароль с солью."""
    return hashlib.sha256((password + salt).encode()).hexdigest()


def generate_salt() -> str:
    """Генерирует случайную соль."""
    return secrets.token_hex(16)


def normalize_currency_code(currency_code: str) -> str:
    """Нормализует код валюты."""
    return currency_code.strip().upper()


def validate_amount(amount: float) -> None:
    """Проверяет корректность суммы."""
    if amount <= 0:
        raise InvalidAmountError(f"Сумма должна быть положительной: {amount}")


@log_domain_action
def register_user(username: str, password: str) -> Tuple[bool, str]:
    """Регистрирует нового пользователя."""
    users_data = load_data("users")
    users = users_data.get("users", [])

    if any(user.get("username") == username for user in users):
        return False, f"Пользователь '{username}' уже существует"

    salt = generate_salt()
    hashed_password = hash_password(password, salt)

    user_id = len(users) + 1
    new_user = User(user_id, username, hashed_password, salt)

    users.append(new_user.to_dict())
    users_data["users"] = users
    save_data("users", users_data)

    portfolios_data = load_data("portfolios")
    portfolios = portfolios_data.get("portfolios", [])
    new_portfolio = Portfolio(user_id)
    portfolios.append(new_portfolio.to_dict())
    portfolios_data["portfolios"] = portfolios
    save_data("portfolios", portfolios_data)

    return True, f"Пользователь '{username}' успешно зарегистрирован (ID: {user_id})"


@log_domain_action
def authenticate_user(username: str, password: str) -> Tuple[bool, Optional[User], str]:
    """Аутентифицирует пользователя."""
    users_data = load_data("users")
    users = users_data.get("users", [])

    for user_data in users:
        if user_data.get("username") == username:
            salt = user_data.get("salt", "")
            hashed_password = hash_password(password, salt)

            if hashed_password == user_data.get("password_hash"):
                user = User(
                    user_data["user_id"],
                    user_data["username"],
                    user_data["password_hash"],
                    user_data["salt"],
                )
                return True, user, "Аутентификация успешна"
            else:
                return False, None, "Неверный пароль"

    return False, None, f"Пользователь '{username}' не найден"


@log_domain_action
def get_exchange_rate(from_currency: str, to_currency: str) -> float:
    """Получает курс обмена между двумя валютами."""
    from_currency = normalize_currency_code(from_currency)
    to_currency = normalize_currency_code(to_currency)

    if from_currency == to_currency:
        return 1.0

    try:
        rates_data = load_data("rates")
        pairs = rates_data.get("pairs", {})

        pair_key = f"{from_currency}_{to_currency}"
        if pair_key in pairs:
            return float(pairs[pair_key]["rate"])

        return 1.0  # Заглушка

    except Exception:
        return 1.0  # Заглушка


@log_domain_action
def buy_currency(user_id: int, currency_code: str, amount: float) -> Tuple[bool, str]:
    """Покупка валюты."""
    try:
        validate_amount(amount)

        currency = get_currency(currency_code)

        portfolios_data = load_data("portfolios")
        portfolios = portfolios_data.get("portfolios", [])

        portfolio = None
        portfolio_idx = -1
        for idx, p in enumerate(portfolios):
            if p.get("user_id") == user_id:
                portfolio = Portfolio.from_dict(p)
                portfolio_idx = idx
                break

        if portfolio is None:
            return False, f"Портфель для пользователя {user_id} не найден"

        rate = get_exchange_rate("USD", currency_code)
        cost_usd = amount * rate

        usd_balance = portfolio.get_currency_balance("USD")
        if usd_balance < cost_usd:
            return (
                False,
                f"Недостаточно средств. Доступно: {usd_balance} USD, требуется: {cost_usd} USD",
            )

        portfolio.add_currency(currency_code, amount)
        portfolio.add_currency("USD", -cost_usd)

        portfolios[portfolio_idx] = portfolio.to_dict()
        portfolios_data["portfolios"] = portfolios
        save_data("portfolios", portfolios_data)

        return True, f"Успешно куплено {amount} {currency_code} за {cost_usd:.2f} USD"

    except Exception as e:
        return False, f"Ошибка при покупке: {str(e)}"


@log_domain_action
def sell_currency(user_id: int, currency_code: str, amount: float) -> Tuple[bool, str]:
    """Продажа валюты."""
    try:
        validate_amount(amount)

        currency = get_currency(currency_code)

        portfolios_data = load_data("portfolios")
        portfolios = portfolios_data.get("portfolios", [])

        portfolio = None
        portfolio_idx = -1
        for idx, p in enumerate(portfolios):
            if p.get("user_id") == user_id:
                portfolio = Portfolio.from_dict(p)
                portfolio_idx = idx
                break

        if portfolio is None:
            return False, f"Портфель для пользователя {user_id} не найден"

        currency_balance = portfolio.get_currency_balance(currency_code)
        if currency_balance < amount:
            return (
                False,
                f"Недостаточно {currency_code}. Доступно: {currency_balance}, требуется: {amount}",
            )

        rate = get_exchange_rate(currency_code, "USD")
        revenue_usd = amount * rate

        portfolio.add_currency(currency_code, -amount)
        portfolio.add_currency("USD", revenue_usd)

        portfolios[portfolio_idx] = portfolio.to_dict()
        portfolios_data["portfolios"] = portfolios
        save_data("portfolios", portfolios_data)

        return (
            True,
            f"Успешно продано {amount} {currency_code} за {revenue_usd:.2f} USD",
        )

    except Exception as e:
        return False, f"Ошибка при продаже: {str(e)}"


def create_test_user() -> Tuple[bool, str]:
    """Создает тестового пользователя."""
    return register_user("testuser", "password123")


def create_test_data() -> str:
    """Создает тестовые данные."""
    success, msg = create_test_user()
    if success:
        return f" {msg}"
    else:
        return f"  {msg}"


@log_domain_action
def get_user_portfolio(user_id: int):
    """Получает портфель пользователя."""
    from .models import Portfolio
    from .utils import load_data

    portfolios_data = load_data("portfolios")
    portfolios = portfolios_data.get("portfolios", [])

    for p in portfolios:
        if p.get("user_id") == user_id:
            return Portfolio.from_dict(p)

    return None


@log_domain_action
def update_exchange_rates() -> tuple:
    """Обновляет курсы валют."""
    return True, "Курсы обновлены (заглушка)"


@log_domain_action
def get_all_rates() -> dict:
    """Получает все доступные курсы валют."""
    from .utils import load_data

    try:
        rates_data = load_data("rates")
        return rates_data.get("pairs", {})
    except Exception:
        return {}


@log_domain_action
def create_test_data() -> str:
    """Создает тестовые данные."""
    success, msg = create_test_user()
    if success:
        return f" {msg}"
    else:
        return f"  {msg}"
