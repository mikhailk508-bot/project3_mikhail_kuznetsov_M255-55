"""
Основные модели данных: User, Wallet, Portfolio
"""

from typing import Dict, Optional


class User:
    """
    Модель пользователя системы.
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
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.salt = salt

    def to_dict(self) -> Dict:
        """
        Преобразование объекта User в словарь.

        Returns:
            Словарь с данными пользователя
        """
        return {
            "user_id": self.user_id,
            "username": self.username,
            "password_hash": self.password_hash,
            "salt": self.salt,
        }

    @staticmethod
    def from_dict(data: Dict) -> "User":
        """
        Создание объекта User из словаря.

        Args:
            data: Словарь с данными пользователя

        Returns:
            Объект User
        """
        return User(
            data["user_id"],
            data["username"],
            data["password_hash"],
            data["salt"],
        )


class Wallet:
    """
    Модель кошелька для хранения валюты.
    """

    def __init__(self, currency_code: str, balance: float = 0.0):
        """
        Инициализация кошелька.

        Args:
            currency_code: Код валюты (например, 'USD', 'EUR')
            balance: Начальный баланс
        """
        self.currency_code = currency_code
        self.balance = balance

    def deposit(self, amount: float) -> bool:
        """
        Пополнение кошелька.

        Args:
            amount: Сумма для пополнения

        Returns:
            True если операция успешна
        """
        if amount <= 0:
            return False
        self.balance += amount
        return True

    def withdraw(self, amount: float) -> bool:
        """
        Снятие средств с кошелька.

        Args:
            amount: Сумма для снятия

        Returns:
            True если операция успешна
        """
        if amount <= 0 or amount > self.balance:
            return False
        self.balance -= amount
        return True

    def to_dict(self) -> Dict:
        """
        Преобразование объекта Wallet в словарь.

        Returns:
            Словарь с данными кошелька
        """
        return {
            "currency_code": self.currency_code,
            "balance": self.balance,
        }

    @staticmethod
    def from_dict(data: Dict) -> "Wallet":
        """
        Создание объекта Wallet из словаря.

        Args:
            data: Словарь с данными кошелька

        Returns:
            Объект Wallet
        """
        return Wallet(data["currency_code"], data["balance"])


class Portfolio:
    """
    Модель портфеля пользователя, содержащего несколько кошельков.
    """

    def __init__(self, user_id: int):
        """
        Инициализация портфеля.

        Args:
            user_id: ID пользователя
        """
        self.user_id = user_id
        self.wallets: Dict[str, Wallet] = {}

    def add_currency(self, currency_code: str, initial_balance: float = 0.0) -> bool:
        """
        Добавление новой валюты в портфель.

        Args:
            currency_code: Код валюты
            initial_balance: Начальный баланс

        Returns:
            True если валюта добавлена
        """
        if currency_code in self.wallets:
            return False
        self.wallets[currency_code] = Wallet(currency_code, initial_balance)
        return True

    def get_wallet(self, currency_code: str) -> Optional[Wallet]:
        """
        Получение кошелька по коду валюты.

        Args:
            currency_code: Код валюты

        Returns:
            Объект Wallet или None
        """
        return self.wallets.get(currency_code)

    def to_dict(self) -> Dict:
        """
        Преобразование объекта Portfolio в словарь.

        Returns:
            Словарь с данными портфеля
        """
        return {
            "user_id": self.user_id,
            "wallets": {
                code: wallet.to_dict() for code, wallet in self.wallets.items()
            },
        }

    @staticmethod
    def from_dict(data: Dict) -> "Portfolio":
        """
        Создание объекта Portfolio из словаря.

        Args:
            data: Словарь с данными портфеля

        Returns:
            Объект Portfolio
        """
        portfolio = Portfolio(data["user_id"])
        for currency_code, wallet_data in data["wallets"].items():
            portfolio.wallets[currency_code] = Wallet.from_dict(wallet_data)
        return portfolio
