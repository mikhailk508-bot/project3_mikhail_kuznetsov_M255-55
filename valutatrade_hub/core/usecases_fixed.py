"""
Бизнес-логика приложения: регистрация, аутентификация, операции с портфелем.
"""

import hashlib
import secrets
from typing import Optional, Tuple

from .models import Portfolio, User
from .utils import load_data, save_data
from .currencies import get_currency
from .exceptions import (
    InsufficientFundsError, CurrencyNotFoundError, ApiRequestError,
    UserNotFoundError, AuthenticationError, InvalidAmountError
)
from .utils import validate_amount, normalize_currency_code
from ..decorators import log_domain_action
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


@log_domain_action("BUY")
def buy_currency(user_id: int, currency_code: str, amount: float) -> Tuple[bool, str]:
    """
    Покупает валюту для пользователя.

    Args:
        user_id: ID пользователя
        currency_code: Код покупаемой валюты
        amount: Сумма для покупки

    Returns:
        Кортеж (успех, сообщение)

    Raises:
        CurrencyNotFoundError: если валюта не найдена
        InvalidAmountError: если сумма невалидна
    """
    # Валидация входа
    if not validate_amount(amount):
        raise InvalidAmountError(f"Недопустимая сумма: {amount}")

    # Проверяем существование валюты
    try:
        currency = get_currency(currency_code)
    except CurrencyNotFoundError:
        raise

    # Получаем портфель пользователя
    from .models import Portfolio
    from ..infra.database import db

    portfolios = db.get_portfolios()
    portfolio_data = next((p for p in portfolios if p['user_id'] == user_id), None)

    if not portfolio_data:
        # Создаем новый портфель
        portfolio = Portfolio(user_id=user_id)
    else:
        portfolio = Portfolio.from_dict(portfolio_data)

    # Получаем курс валюты к USD
    from . import get_exchange_rate
    try:
        rate = get_exchange_rate('USD', currency_code)
    except Exception as e:
        return False, f"Не удалось получить курс валюты: {str(e)}"

    # Рассчитываем стоимость в USD
    cost_usd = amount * (1 / rate)  # amount в целевой валюте -> стоимость в USD

    # Проверяем, достаточно ли USD у пользователя
    usd_balance = portfolio.get_wallet('USD').balance if 'USD' in portfolio.wallets else 0

    if usd_balance < cost_usd:
        return False, f"Недостаточно средств. Нужно: {cost_usd:.2f} USD, доступно: {usd_balance:.2f} USD"

    # Выполняем покупку
    try:
        # Снимаем USD
        if 'USD' in portfolio.wallets:
            portfolio.wallets['USD'].balance -= cost_usd
        else:
            portfolio.add_currency('USD', -cost_usd)

        # Добавляем купленную валюту
        if currency_code in portfolio.wallets:
            portfolio.wallets[currency_code].balance += amount
        else:
            portfolio.add_currency(currency_code, amount)

        # Сохраняем изменения
        portfolios = db.get_portfolios()

        # Ищем существующий портфель
        portfolio_found = False
        for i, p in enumerate(portfolios):
            if p['user_id'] == user_id:
                portfolios[i] = portfolio.to_dict()
                portfolio_found = True
                break

        if not portfolio_found:
            portfolios.append(portfolio.to_dict())

        db.save_portfolios(portfolios)

        return True, f"Успешно куплено {amount} {currency_code} за {cost_usd:.2f} USD"

    except Exception as e:
        return False, f"Ошибка при покупке: {str(e)}"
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


@log_domain_action("SELL")
def sell_currency(user_id: int, currency_code: str, amount: float) -> Tuple[bool, str]:
    """
    Продает валюту пользователя.

    Args:
        user_id: ID пользователя
        currency_code: Код продаваемой валюты
        amount: Сумма для продажи

    Returns:
        Кортеж (успех, сообщение)

    Raises:
        CurrencyNotFoundError: если валюта не найдена
        InvalidAmountError: если сумма невалидна
        InsufficientFundsError: если недостаточно средств
    """
    # Валидация входа
    from .utils import validate_amount
    from .exceptions import InvalidAmountError, InsufficientFundsError

    if not validate_amount(amount):
        raise InvalidAmountError(f"Недопустимая сумма: {amount}")

    # Проверяем существование валюты
    from .currencies import get_currency
    from .exceptions import CurrencyNotFoundError
    try:
        currency = get_currency(currency_code)
    except CurrencyNotFoundError:
        raise

    # Получаем портфель пользователя
    from .models import Portfolio
    from ..infra.database import db
    from . import get_user_portfolio

    portfolio = get_user_portfolio(user_id)
    if not portfolio:
        raise InsufficientFundsError(0, amount, currency_code)

    # Проверяем, достаточно ли валюты у пользователя
    if currency_code not in portfolio.wallets:
        raise InsufficientFundsError(0, amount, currency_code)

    wallet = portfolio.wallets[currency_code]
    if wallet.balance < amount:
        raise InsufficientFundsError(wallet.balance, amount, currency_code)

    # Получаем курс валюты к USD
    from . import get_exchange_rate
    try:
        rate = get_exchange_rate(currency_code, 'USD')
    except Exception as e:
        return False, f"Не удалось получить курс валюты: {str(e)}"

    # Рассчитываем выручку в USD
    revenue_usd = amount * rate

    # Выполняем продажу
    try:
        # Снимаем продаваемую валюту
        wallet.balance -= amount

        # Если баланс стал 0, удаляем кошелек (опционально)
        if wallet.balance == 0:
            del portfolio.wallets[currency_code]

        # Добавляем USD
        if 'USD' in portfolio.wallets:
            portfolio.wallets['USD'].balance += revenue_usd
        else:
            portfolio.add_currency('USD', revenue_usd)

        # Сохраняем изменения
        portfolios = db.get_portfolios()

        # Ищем существующий портфель
        for i, p in enumerate(portfolios):
            if p['user_id'] == user_id:
                portfolios[i] = portfolio.to_dict()
                break

        db.save_portfolios(portfolios)

        return True, f"Успешно продано {amount} {currency_code} за {revenue_usd:.2f} USD"

    except Exception as e:
        return False, f"Ошибка при продаже: {str(e)}"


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


def create_test_data():
    """
    Создание тестовых данных для разработки и тестирования.
    Создает тестовых пользователей, портфели и начальные балансы.
    """

    print("Создание тестовых данных...")

    # Создаем тестового пользователя
    test_user = User(id=1, username="testuser", email="test@example.com")

    # Создаем тестовый портфель
    test_portfolio = Portfolio(id=1, user_id=1, name="Основной портфель")

    # Добавляем начальные балансы
    test_portfolio.add_funds("USD", 1000.0)
    test_portfolio.add_funds("EUR", 500.0)
    test_portfolio.add_funds("BTC", 0.1)

    # Сохраняем в базу данных
    try:
        db.save_user(test_user)
        db.save_portfolio(test_portfolio)
        print("✅ Тестовые данные созданы успешно")
        print(f"   Пользователь: {test_user.username}")
        print(f"   Портфель: {test_portfolio.name}")
        print(f"   Балансы: {test_portfolio.get_balances()}")
    except Exception as e:

        raise OperationError(f"Ошибка создания тестовых данных: {e}") from e


def get_currency_codes() -> list:
    """
    Возвращает список кодов валют, доступных в системе.
    """
    # Временная реализация - возвращаем список известных валют
    known_currencies = [
        "USD",
        "EUR",
        "GBP",
        "JPY",
        "CHF",
        "CAD",
        "AUD",
        "CNY",
        "BTC",
        "ETH",
        "LTC",
        "XRP",
        "BCH",
        "ADA",
        "DOT",
        "DOGE",
    ]
    return known_currencies


def get_supported_currencies() -> list:
    """
    Возвращает список поддерживаемых валют.
    """
    # Временная реализация - можно расширить в будущем
    return [
        "USD",
        "EUR",
        "GBP",
        "JPY",
        "CHF",
        "CAD",
        "AUD",
        "CNY",
        "BTC",
        "ETH",
        "LTC",
        "XRP",
        "BCH",
        "ADA",
        "DOT",
        "DOGE",
    ]


def get_currency_balance(user_id: int, currency: str) -> float:
    """
    Возвращает баланс пользователя по конкретной валюте.
    """

    portfolio = db.get_portfolio_by_user_id(user_id)
    if portfolio and currency in portfolio.wallets:
        return portfolio.wallets[currency]
    return 0.0


def withdraw_funds(user_id: int, currency: str, amount: float) -> tuple[bool, str]:
    """
    Снимает средства с баланса пользователя.
    """

    try:
        portfolio = db.get_portfolio_by_user_id(user_id)
        if not portfolio:
            return False, "Портфель не найден"

        current_balance = portfolio.wallets.get(currency, 0.0)
        if current_balance < amount:
            raise InsufficientFundsError(current_balance, amount, currency)

        portfolio.wallets[currency] = current_balance - amount
        db.save_portfolio(portfolio)
        return True, "Средства успешно сняты"
    except InsufficientFundsError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Ошибка при снятии средств: {e}"


def update_exchange_rates() -> tuple[bool, str]:
    """
    Обновляет курсы валют из внешнего источника.
    В текущей реализации использует мок-данные.
    """

    try:
        # Мок-данные для примера
        new_rates = {
            "USD": 1.0,
            "EUR": 0.85,
            "GBP": 0.75,
            "JPY": 110.0,
            "CHF": 0.92,
            "CAD": 1.25,
            "AUD": 1.35,
            "CNY": 6.45,
            "BTC": 45000.0,
            "ETH": 3000.0,
            "LTC": 150.0,
            "XRP": 0.75,
            "BCH": 400.0,
            "ADA": 1.2,
            "DOT": 25.0,
            "DOGE": 0.15,
        }

        # Сохраняем в базу
        db.save_rates(new_rates)
        return True, "Курсы валют обновлены успешно"
    except Exception as e:

        raise ApiRequestError(f"Не удалось обновить курсы валют: {e}") from e
