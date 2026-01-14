"""
Модуль декораторов для ValutaTrade Hub.

Содержит декоратор @log_action для логирования операций пользователя.
"""

import functools
from datetime import datetime
from typing import Callable, Optional

from valutatrade_hub.logging_config import log_action_event, logger


def log_action(action_name: Optional[str] = None, verbose: bool = False):
    """
    Декоратор для логирования действий пользователя.

    Логирует на уровне INFO следующую структуру:
        timestamp (ISO), action (BUY/SELL/REGISTER/LOGIN),
        username (или user_id),
        currency_code, amount,
        rate и base (если применимо),
        result (OK/ERROR), error_type/error_message при исключениях.

    Args:
        action_name: Название действия (если None, берется из имени функции)
        verbose: Подробное логирование (добавляет контекст)

    Returns:
        Декорированная функция
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Определяем имя действия
            action = action_name or func.__name__.upper()

            # Извлекаем параметры для логирования из аргументов функции
            log_params = {
                "action": action,
                "timestamp": datetime.utcnow().isoformat() + "Z",
            }

            # Пытаемся извлечь user_id и username из аргументов
            try:
                # Ищем user_id в позиционных аргументах
                for arg in args:
                    if isinstance(arg, (int, str)) and str(arg).isdigit():
                        log_params["user_id"] = int(arg)
                        break
                    elif hasattr(arg, "user_id"):
                        log_params["user_id"] = arg.user_id
                        if hasattr(arg, "username"):
                            log_params["username"] = arg.username
                        break

                # Ищем в keyword arguments
                if "user_id" in kwargs:
                    log_params["user_id"] = kwargs["user_id"]
                if "username" in kwargs:
                    log_params["username"] = kwargs["username"]

                # Ищем другие параметры
                for key in ["currency_code", "currency", "from_code", "to_code"]:
                    if key in kwargs:
                        log_params["currency_code"] = kwargs[key]
                        break

                if "amount" in kwargs:
                    log_params["amount"] = kwargs["amount"]
                if "rate" in kwargs:
                    log_params["rate"] = kwargs["rate"]

            except Exception:
                pass  # Не прерываем выполнение если не удалось извлечь параметры

            try:
                # Выполняем функцию
                result = func(*args, **kwargs)

                # Если verbose, добавляем результат в логи
                if verbose and result is not None:
                    if isinstance(result, tuple) and len(result) > 1:
                        # Для функций, возвращающих (success, message)
                        log_params["success"] = result[0]
                        if len(result) > 1:
                            log_params["message"] = str(result[1])
                    else:
                        log_params["result_data"] = str(result)

                # Логируем успешное выполнение
                log_action_event(
                    action=action,
                    result="OK",
                    **{
                        k: v
                        for k, v in log_params.items()
                        if k != "action" and k != "result"
                    },
                )

                return result

            except Exception as e:
                # Логируем ошибку
                log_action_event(
                    action=action,
                    result="ERROR",
                    error_type=type(e).__name__,
                    error_message=str(e),
                    **{
                        k: v
                        for k, v in log_params.items()
                        if k != "action" and k != "result"
                    },
                )

                # Пробрасываем исключение дальше
                raise

        return wrapper

    return decorator


def log_deprecated(alternative: Optional[str] = None):
    """
    Декоратор для логирования использования устаревших функций.

    Args:
        alternative: Альтернативная функция для использования

    Returns:
        Декорированная функция
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            message = f"Используется устаревшая функция: {func.__name__}"
            if alternative:
                message += f". Используйте вместо неё: {alternative}"

            logger.warning(
                message,
                extra={
                    "action": "DEPRECATED_CALL",
                    "function": func.__name__,
                    "alternative": alternative,
                },
            )

            return func(*args, **kwargs)

        return wrapper

    return decorator


def log_performance(threshold_seconds: float = 1.0):
    """
    Декоратор для логирования времени выполнения функций.

    Args:
        threshold_seconds: Порог для логирования (секунды)

    Returns:
        Декорированная функция
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = datetime.utcnow()

            try:
                result = func(*args, **kwargs)
                return result
            finally:
                end_time = datetime.utcnow()
                duration = (end_time - start_time).total_seconds()

                if duration > threshold_seconds:
                    logger.warning(
                        f"Функция {func.__name__} выполнялась {duration:.2f} секунд",
                        extra={
                            "action": "PERFORMANCE_WARNING",
                            "function": func.__name__,
                            "duration": duration,
                            "threshold": threshold_seconds,
                        },
                    )

        return wrapper

    return decorator


def validate_input(*validators):
    """
    Декоратор для валидации входных параметров функции.

    Args:
        *validators: Список функций-валидаторов

    Returns:
        Декорированная функция
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Валидируем аргументы
            for validator in validators:
                try:
                    validator(*args, **kwargs)
                except Exception as e:
                    logger.error(
                        f"Валидация входных параметров для {func.__name__} не пройдена",
                        extra={
                            "action": "VALIDATION_ERROR",
                            "function": func.__name__,
                            "validator": validator.__name__,
                            "error": str(e),
                        },
                    )
                    raise

            return func(*args, **kwargs)

        return wrapper

    return decorator


def log_domain_action(func):
    """
    Декоратор для логирования доменных действий (упрощенная версия log_action).

    Args:
        func: Декорируемая функция

    Returns:
        Обернутая функция с логированием
    """
    import functools
    import logging

    logger = logging.getLogger("domain_actions")

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            # Логируем начало выполнения
            logger.info(f"Starting {func.__name__} with args={args}, kwargs={kwargs}")

            # Выполняем функцию
            result = func(*args, **kwargs)

            # Логируем успешное завершение
            logger.info(f"Completed {func.__name__} successfully")

            return result

        except Exception as e:
            # Логируем ошибку
            logger.error(f"Error in {func.__name__}: {str(e)}", exc_info=True)
            raise

    return wrapper
