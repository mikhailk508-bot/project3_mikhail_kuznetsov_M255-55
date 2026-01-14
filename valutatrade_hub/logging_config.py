"""
Модуль настройки логирования для ValutaTrade Hub.

Настраивает систему логирования с ротацией файлов,
форматированием записей и различными уровнями логирования.
"""

import json
import logging
import logging.handlers
from datetime import datetime

from valutatrade_hub.infra.settings import settings


class JSONFormatter(logging.Formatter):
    """
    Форматтер для JSON логов.

    Преобразует записи логов в формат JSON для удобства обработки.
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Форматирование записи лога в JSON.

        Args:
            record: Запись лога

        Returns:
            Строка JSON с данными лога
        """
        log_record = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Добавляем дополнительные поля из extra
        if hasattr(record, "action"):
            log_record["action"] = record.action
        if hasattr(record, "user_id"):
            log_record["user_id"] = record.user_id
        if hasattr(record, "username"):
            log_record["username"] = record.username
        if hasattr(record, "currency_code"):
            log_record["currency_code"] = record.currency_code
        if hasattr(record, "amount"):
            log_record["amount"] = record.amount
        if hasattr(record, "rate"):
            log_record["rate"] = record.rate
        if hasattr(record, "result"):
            log_record["result"] = record.result
        if hasattr(record, "error_type"):
            log_record["error_type"] = record.error_type
        if hasattr(record, "error_message"):
            log_record["error_message"] = record.error_message

        # Добавляем информацию об исключении, если есть
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_record, ensure_ascii=False)


class TextFormatter(logging.Formatter):
    """
    Форматтер для текстовых логов.

    Создает человекочитаемые записи логов.
    """

    def __init__(self):
        super().__init__(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

    def format(self, record: logging.LogRecord) -> str:
        """
        Форматирование записи лога в текстовом формате.

        Args:
            record: Запись лога

        Returns:
            Строка с форматированным логом
        """
        # Добавляем дополнительные поля к сообщению
        extra_parts = []

        if hasattr(record, "action"):
            extra_parts.append(f"action={record.action}")
        if hasattr(record, "user_id"):
            extra_parts.append(f"user_id={record.user_id}")
        if hasattr(record, "username"):
            extra_parts.append(f"username={record.username}")
        if hasattr(record, "currency_code"):
            extra_parts.append(f"currency={record.currency_code}")
        if hasattr(record, "amount"):
            extra_parts.append(f"amount={record.amount}")
        if hasattr(record, "rate"):
            extra_parts.append(f"rate={record.rate}")
        if hasattr(record, "result"):
            extra_parts.append(f"result={record.result}")

        if extra_parts:
            # Модифицируем сообщение, добавляя дополнительные поля
            original_message = record.getMessage()
            record.msg = f"{original_message} [{' '.join(extra_parts)}]"

        result = super().format(record)

        # Восстанавливаем оригинальное сообщение
        record.msg = record.getMessage()

        return result


def setup_logging() -> logging.Logger:
    """
    Настройка системы логирования.

    Returns:
        Настроенный логгер
    """
    # Создаем логгер
    logger = logging.getLogger("valutatrade")

    # Устанавливаем уровень логирования
    log_level = getattr(logging, settings.get("LOG_LEVEL", "INFO"))
    logger.setLevel(log_level)

    # Очищаем существующие обработчики
    logger.handlers.clear()

    # Выбираем форматтер в зависимости от настроек
    log_format = settings.get("LOG_FORMAT", "text")

    if log_format == "json":
        formatter = JSONFormatter()
    else:
        formatter = TextFormatter()

    # Настраиваем обработчик для файла с ротацией
    log_file = settings.get_full_path("actions_log")
    max_size_mb = settings.get("LOG_MAX_SIZE_MB", 10)
    backup_count = settings.get("LOG_BACKUP_COUNT", 5)

    file_handler = logging.handlers.RotatingFileHandler(
        filename=log_file,
        maxBytes=max_size_mb * 1024 * 1024,  # Конвертируем MB в байты
        backupCount=backup_count,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(log_level)

    # Настраиваем обработчик для консоли (только для разработки)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.WARNING)  # В консоль только WARNING и выше

    # Добавляем обработчики к логгеру
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    # Отключаем propagation для корневого логгера
    logger.propagate = False

    return logger


# Создаем и инициализируем логгер
logger = setup_logging()


# Логгер для конкретных модулей
def get_module_logger(module_name: str) -> logging.Logger:
    """
    Получение логгера для конкретного модуля.

    Args:
        module_name: Имя модуля

    Returns:
        Логгер для модуля
    """
    return logging.getLogger(f"valutatrade.{module_name}")


# Функции для удобного логирования
def log_action_event(
    action: str,
    user_id: int = None,
    username: str = None,
    currency_code: str = None,
    amount: float = None,
    rate: float = None,
    result: str = "OK",
    error_type: str = None,
    error_message: str = None,
    **kwargs,
) -> None:
    """
    Логирование события действия.

    Args:
        action: Название действия
        user_id: ID пользователя
        username: Имя пользователя
        currency_code: Код валюты
        amount: Сумма
        rate: Курс
        result: Результат ("OK" или "ERROR")
        error_type: Тип ошибки (если result="ERROR")
        error_message: Сообщение об ошибке
        **kwargs: Дополнительные параметры
    """
    extra = {
        "action": action,
        "result": result,
    }

    if user_id is not None:
        extra["user_id"] = user_id
    if username is not None:
        extra["username"] = username
    if currency_code is not None:
        extra["currency_code"] = currency_code
    if amount is not None:
        extra["amount"] = amount
    if rate is not None:
        extra["rate"] = rate
    if error_type is not None:
        extra["error_type"] = error_type
    if error_message is not None:
        extra["error_message"] = error_message

    # Добавляем дополнительные поля
    for key, value in kwargs.items():
        extra[key] = value

    if result == "OK":
        logger.info(f"{action} completed successfully", extra=extra)
    else:
        logger.error(
            f"{action} failed: {error_message or 'Unknown error'}", extra=extra
        )
