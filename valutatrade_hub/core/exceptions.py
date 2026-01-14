"""
Пользовательские исключения для Valutatrade Hub.
"""


class ValutaTradeError(Exception):
    """Базовое исключение для проекта"""

    pass


class InsufficientFundsError(ValutaTradeError):
    """Недостаточно средств"""

    def __init__(self, available: float, required: float, code: str):
        self.available = available
        self.required = required
        self.code = code
        message = f"Недостаточно средств: доступно {available} {code}, требуется {required} {code}"
        super().__init__(message)


class CurrencyNotFoundError(ValutaTradeError):
    """Неизвестная валюта"""

    def __init__(self, code: str):
        self.code = code
        message = f"Неизвестная валюта '{code}'"
        super().__init__(message)


class ApiRequestError(ValutaTradeError):
    """Сбой внешнего API"""

    def __init__(self, reason: str = "неизвестная ошибка"):
        self.reason = reason
        message = f"Ошибка при обращении к внешнему API: {reason}"
        super().__init__(message)


class ConfigurationError(ValutaTradeError):
    """Ошибка конфигурации"""

    pass


class UserNotFoundError(ValutaTradeError):
    """Пользователь не найден"""

    pass


class AuthenticationError(ValutaTradeError):
    """Ошибка аутентификации"""

    pass


class InvalidAmountError(ValutaTradeError):
    """Недопустимая сумма"""

    pass


class DatabaseError(ValutaTradeError):
    """Ошибка базы данных."""

    pass


class OperationError(ValutaTradeError):
    """Ошибка операции."""

    pass


class ExchangeRateError(ValutaTradeError):
    """Ошибка получения курса валют."""

    pass
