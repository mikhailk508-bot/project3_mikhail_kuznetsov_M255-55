"""
Основные модели данных: User, Wallet, Portfolio.
Реализует приватные поля и защищенные методы.
"""

from typing import Any, Dict, Optional

from .exceptions import InsufficientFundsError


class User:
    """
    Модель пользователя системы с приватными полями.
    """

    def __init__(self, user_id: int, username: str, password_hash: str, salt: str):
        """
        Инициализация пользователя.

        Args:
            user_id: Уникальный идентификатор пользователя
            username: Имя пользователя
            password_hash: Хэш пароля
            salt: Соль для хэширования
        """
        self._user_id = user_id
        self._username = username
        self._password_hash = password_hash
        self._salt = salt

    # Геттеры для приватных полей
    @property
    def user_id(self) -> int:
        """Возвращает ID пользователя."""
        return self._user_id

    @property
    def username(self) -> str:
        """Возвращает имя пользователя."""
        return self._username

    @property
    def password_hash(self) -> str:
        """Возвращает хэш пароля (только для внутреннего использования)."""
        return self._password_hash

    @property
    def salt(self) -> str:
        """Возвращает соль (только для внутреннего использования)."""
        return self._salt

    # Свойство id для совместимости (возвращает user_id)
    @property
    def id(self) -> int:
        """Свойство для совместимости, возвращает user_id."""
        return self._user_id

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразование объекта User в словарь.

        Returns:
            Словарь с данными пользователя
        """
        return {
            "user_id": self._user_id,
            "username": self._username,
            "password_hash": self._password_hash,
            "salt": self._salt,
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "User":
        """
        Создание объекта User из словаря.

        Args:
            data: Словарь с данными пользователя

        Returns:
            Объект User
        """
        return User(
            user_id=data["user_id"],
            username=data["username"],
            password_hash=data["password_hash"],
            salt=data["salt"],
        )

    def __repr__(self) -> str:
        """Строковое представление для отладки."""
        return f"User(id={self._user_id}, username='{self._username}')"


class Wallet:
    """
    Модель кошелька с приватными полями.
    """

    def __init__(self, currency_code: str, balance: float = 0.0):
        """
        Инициализация кошелька.

        Args:
            currency_code: Код валюты
            balance: Начальный баланс
        """
        self._currency_code = currency_code.upper()
        self._balance = balance

    # Геттеры
    @property
    def currency_code(self) -> str:
        """Возвращает код валюты."""
        return self._currency_code

    @property
    def balance(self) -> float:
        """Возвращает баланс."""
        return self._balance

    @balance.setter
    def balance(self, value: float):
        """Устанавливает баланс с защитой от отрицательных значений."""
        if value < 0:
            raise ValueError("Баланс не может быть отрицательным")
        self._balance = value

    # Защищенные методы для операций
    def deposit(self, amount: float) -> None:
        """
        Пополнение кошелька.

        Args:
            amount: Сумма пополнения

        Raises:
            ValueError: если сумма отрицательная
        """
        if amount <= 0:
            raise ValueError("Сумма пополнения должна быть положительной")
        self._balance += amount

    def withdraw(self, amount: float) -> None:
        """
        Снятие средств с кошелька.

        Args:
            amount: Сумма снятия

        Raises:
            InsufficientFundsError: если недостаточно средств
            ValueError: если сумма отрицательная
        """
        if amount <= 0:
            raise ValueError("Сумма снятия должна быть положительной")
        if amount > self._balance:
            raise InsufficientFundsError(self._balance, amount, self._currency_code)
        self._balance -= amount

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразование объекта Wallet в словарь.

        Returns:
            Словарь с данными кошелька
        """
        return {
            "currency_code": self._currency_code,
            "balance": self._balance,
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Wallet":
        """
        Создание объекта Wallet из словаря.

        Args:
            data: Словарь с данными кошелька

        Returns:
            Объект Wallet
        """
        return Wallet(
            currency_code=data["currency_code"],
            balance=data["balance"],
        )

    def __repr__(self) -> str:
        """Строковое представление для отладки."""
        return f"Wallet(currency='{self._currency_code}', balance={self._balance})"


class Portfolio:
    """
    Модель портфеля пользователя с приватными полями.
    """

    def __init__(self, user_id: int):
        """
        Инициализация портфеля.

        Args:
            user_id: ID пользователя
        """
        self._user_id = user_id
        self._wallets: Dict[str, Wallet] = {}

    # Геттеры
    @property
    def user_id(self) -> int:
        """Возвращает ID пользователя."""
        return self._user_id

    @property
    def wallets(self) -> Dict[str, Wallet]:
        """Возвращает словарь кошельков."""
        return self._wallets.copy()  # Возвращаем копию для защиты инкапсуляции

    # Публичные методы
    def add_currency(self, currency_code: str, initial_balance: float = 0.0) -> None:
        """
        Добавляет валюту в портфель.

        Args:
            currency_code: Код валюты
            initial_balance: Начальный баланс

        Raises:
            ValueError: если валюта уже существует или баланс отрицательный
        """
        currency_code = currency_code.upper()
        if currency_code in self._wallets:
            raise ValueError(f"Валюта {currency_code} уже есть в портфеле")

        if initial_balance < 0:
            raise ValueError("Начальный баланс не может быть отрицательным")

        self._wallets[currency_code] = Wallet(currency_code, initial_balance)

    def get_wallet(self, currency_code: str) -> Optional[Wallet]:
        """
        Возвращает кошелек по коду валюты.

        Args:
            currency_code: Код валюты

        Returns:
            Объект Wallet или None, если не найден
        """
        return self._wallets.get(currency_code.upper())

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразование объекта Portfolio в словарь.

        Returns:
            Словарь с данными портфеля
        """
        return {
            "user_id": self._user_id,
            "wallets": {
                code: wallet.to_dict() for code, wallet in self._wallets.items()
            },
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Portfolio":
        """
        Создание объекта Portfolio из словаря.

        Args:
            data: Словарь с данными портфеля

        Returns:
            Объект Portfolio
        """
        portfolio = Portfolio(user_id=data["user_id"])
        for currency_code, wallet_data in data.get("wallets", {}).items():
            portfolio._wallets[currency_code] = Wallet.from_dict(wallet_data)
        return portfolio

    def __repr__(self) -> str:
        """Строковое представление для отладки."""
        currencies = ", ".join(self._wallets.keys())
        return f"Portfolio(user_id={self._user_id}, currencies=[{currencies}])"
