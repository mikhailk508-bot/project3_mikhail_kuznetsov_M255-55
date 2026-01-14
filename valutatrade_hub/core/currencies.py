"""
Модуль иерархии валют.
Реализует абстрактный класс Currency и его наследников.
"""

from abc import ABC, abstractmethod
from typing import Dict


class Currency(ABC):
    """
    Абстрактный базовый класс для всех валют.

    Атрибуты:
        name (str): человекочитаемое имя валюты
        code (str): ISO-код или тикер (2-5 символов, верхний регистр)
    """

    def __init__(self, name: str, code: str):
        """
        Инициализация валюты.

        Args:
            name: человекочитаемое имя валюты
            code: код валюты
        """
        self._name = name
        self._code = code.upper()

    @property
    def name(self) -> str:
        """Возвращает имя валюты."""
        return self._name

    @property
    def code(self) -> str:
        """Возвращает код валюты."""
        return self._code

    @abstractmethod
    def get_display_info(self) -> str:
        """
        Возвращает строковое представление валюты для UI/логов.

        Returns:
            Строка с информацией о валюте
        """
        pass

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', code='{self.code}')"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class FiatCurrency(Currency):
    """
    Класс для фиатных (традиционных) валют.

    Дополнительный атрибут:
        issuing_country (str): страна или зона эмиссии
    """

    def __init__(self, name: str, code: str, issuing_country: str):
        """
        Инициализация фиатной валюты.

        Args:
            name: человекочитаемое имя валюты
            code: код валюты
            issuing_country: страна или зона эмиссии
        """
        super().__init__(name, code)
        self._issuing_country = issuing_country

    @property
    def issuing_country(self) -> str:
        """Возвращает страну эмиссии."""
        return self._issuing_country

    def get_display_info(self) -> str:
        """
        Возвращает строковое представление фиатной валюты.

        Returns:
            Строка в формате: "[FIAT] CODE - Name (Issuing: Country)"
        """
        return f"[FIAT] {self.code} — {self.name} (Issuing: {self.issuing_country})"


class CryptoCurrency(Currency):
    """
    Класс для криптовалют.

    Дополнительные атрибуты:
        algorithm (str): алгоритм консенсуса/хэширования
        market_cap (float): рыночная капитализация
    """

    def __init__(self, name: str, code: str, algorithm: str, market_cap: float = 0.0):
        """
        Инициализация криптовалюты.

        Args:
            name: человекочитаемое имя валюты
            code: код валюты
            algorithm: алгоритм (например, "SHA-256", "Ethash")
            market_cap: рыночная капитализация
        """
        super().__init__(name, code)
        self._algorithm = algorithm
        self._market_cap = market_cap

    @property
    def algorithm(self) -> str:
        """Возвращает алгоритм криптовалюты."""
        return self._algorithm

    @property
    def market_cap(self) -> float:
        """Возвращает рыночную капитализацию."""
        return self._market_cap

    def get_display_info(self) -> str:
        """
        Возвращает строковое представление криптовалюты.

        Returns:
            Строка в формате: "[CRYPTO] CODE - Name (Algo: Algorithm, MCAP: MarketCap)"
        """
        # Форматируем market_cap для читаемости
        if self.market_cap >= 1e12:
            mcap_str = f"{self.market_cap / 1e12:.2f}T"
        elif self.market_cap >= 1e9:
            mcap_str = f"{self.market_cap / 1e9:.2f}B"
        elif self.market_cap >= 1e6:
            mcap_str = f"{self.market_cap / 1e6:.2f}M"
        else:
            mcap_str = f"{self.market_cap:.2f}"

        return f"[CRYPTO] {self.code} — {self.name} (Algo: {self.algorithm}, MCAP: {mcap_str})"


# Реестр валют
class CurrencyRegistry:
    """Реестр всех доступных валют."""

    _instance = None
    _currencies: Dict[str, Currency] = {}

    def __new__(cls):
        """Singleton паттерн."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize_currencies()
        return cls._instance

    def _initialize_currencies(self):
        """Инициализация стандартных валют."""
        # Фиатные валюты
        self._currencies["USD"] = FiatCurrency("US Dollar", "USD", "United States")
        self._currencies["EUR"] = FiatCurrency("Euro", "EUR", "Eurozone")
        self._currencies["GBP"] = FiatCurrency("British Pound", "GBP", "United Kingdom")
        self._currencies["JPY"] = FiatCurrency("Japanese Yen", "JPY", "Japan")
        self._currencies["RUB"] = FiatCurrency("Russian Ruble", "RUB", "Russia")

        # Криптовалюты
        self._currencies["BTC"] = CryptoCurrency("Bitcoin", "BTC", "SHA-256", 1.2e12)
        self._currencies["ETH"] = CryptoCurrency("Ethereum", "ETH", "Ethash", 400e9)
        self._currencies["USDT"] = CryptoCurrency("Tether", "USDT", "Multiple", 110e9)

    def get_currency(self, code: str) -> Currency:
        """
        Возвращает валюту по коду.

        Args:
            code: код валюты

        Returns:
            Объект Currency
        """
        code = code.upper()
        if code not in self._currencies:
            from .exceptions import CurrencyNotFoundError

            raise CurrencyNotFoundError(code)
        return self._currencies[code]

    def get_all_currencies(self) -> Dict[str, Currency]:
        """Возвращает все зарегистрированные валюты."""
        return self._currencies.copy()


# Глобальный экземпляр реестра и фабричная функция
_registry = CurrencyRegistry()


def get_currency(code: str) -> Currency:
    """
    Фабричный метод для получения валюты по коду.

    Args:
        code: код валюты

    Returns:
        Объект Currency
    """
    return _registry.get_currency(code)


def get_all_currencies() -> Dict[str, Currency]:
    """Возвращает все доступные валюты."""
    return _registry.get_all_currencies()
