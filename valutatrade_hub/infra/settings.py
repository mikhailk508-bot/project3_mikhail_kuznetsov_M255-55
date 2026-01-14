"""
Модуль SettingsLoader - Singleton для управления конфигурацией приложения.

Реализация через __new__ для простоты и читабельности.
Гарантирует существование только одного экземпляра в приложении.
"""

import json
from pathlib import Path
from typing import Any, Dict, Optional

from valutatrade_hub.core.exceptions import ConfigurationError


class SettingsLoader:
    """
    Singleton класс для загрузки и управления конфигурацией.

    Загружает настройки из:
    1. Значений по умолчанию
    2. pyproject.toml (секция [tool.valutatrade])
    3. config.json (опционально)

    Гарантирует, что в приложении существует ровно один экземпляр.
    """

    _instance: Optional["SettingsLoader"] = None
    _settings: Dict[str, Any] = {}
    _initialized = False

    def __new__(cls):
        """
        Переопределение __new__ для реализации паттерна Singleton.

        Возвращает существующий экземпляр или создаёт новый.
        Этот подход выбран для простоты и читабельности кода.
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """
        Инициализация настроек.

        Защита от повторной инициализации гарантирует,
        что настройки загружаются только один раз.
        """
        if not self._initialized:
            self._load_settings()
            self._initialized = True

    def _load_settings(self) -> None:
        """Загрузка настроек из всех источников."""
        # Определяем базовую директорию проекта
        base_dir = Path(__file__).parent.parent.parent

        # Настройки по умолчанию
        self._settings = {
            # Пути
            "BASE_DIR": str(base_dir),
            "DATA_DIR": str(base_dir / "data"),
            "LOGS_DIR": str(base_dir / "logs"),
            # Файлы данных
            "USERS_FILE": "users.json",
            "PORTFOLIOS_FILE": "portfolios.json",
            "RATES_FILE": "rates.json",
            "ACTIONS_LOG": "actions.log",
            # Настройки валют
            "DEFAULT_BASE_CURRENCY": "USD",
            "SUPPORTED_FIAT": ["USD", "EUR", "GBP", "JPY", "CHF", "RUB"],
            "SUPPORTED_CRYPTO": ["BTC", "ETH", "LTC", "XRP", "ADA"],
            # Настройки API и курсов
            "RATES_TTL_SECONDS": 300,  # 5 минут
            "API_TIMEOUT": 10,
            "API_BASE_URL": "https://api.exchangerate-api.com/v4/latest/",
            # Настройки логирования
            "LOG_LEVEL": "INFO",
            "LOG_FORMAT": "text",  # "text" или "json"
            "LOG_MAX_SIZE_MB": 10,
            "LOG_BACKUP_COUNT": 5,
            # Настройки безопасности
            "MAX_LOGIN_ATTEMPTS": 3,
            "SESSION_TIMEOUT_MINUTES": 30,
            "PASSWORD_MIN_LENGTH": 4,
            # Настройки приложения
            "APP_NAME": "ValutaTrade Hub",
            "APP_VERSION": "3.0",
            "DEFAULT_STARTING_BALANCE": {"USD": 10000.0, "BTC": 0.5, "EUR": 500.0},
        }

        # Загружаем кастомные настройки из pyproject.toml
        self._load_pyproject_settings()

        # Загружаем кастомные настройки из config.json (если есть)
        self._load_json_settings()

        # Создаем необходимые директории
        self._create_directories()

    def _load_pyproject_settings(self) -> None:
        """Загрузка настроек из pyproject.toml."""
        try:
            import tomli

            config_path = Path(__file__).parent.parent.parent / "pyproject.toml"

            if config_path.exists():
                with open(config_path, "rb") as f:
                    pyproject = tomli.load(f)

                # Извлекаем настройки из секции [tool.valutatrade]
                if "tool" in pyproject and "valutatrade" in pyproject["tool"]:
                    valuta_settings = pyproject["tool"]["valutatrade"]

                    # Рекурсивно обновляем настройки
                    self._update_settings_recursive(valuta_settings, self._settings)

        except ImportError:
            # tomli не установлен, пропускаем загрузку из pyproject.toml
            pass
        except Exception as e:
            success = False
            message = f"Ошибка: {e}"
            print(
                print(
                    f"   • Создание {len(self.get_all_currencies())} валют: {success}, "
                    f"сообщение: {message}"
                )
            )

    def _load_json_settings(self) -> None:
        """Загрузка настроек из config.json."""
        try:
            config_path = Path(__file__).parent.parent.parent / "config.json"

            if config_path.exists():
                with open(config_path, encoding="utf-8") as f:
                    custom_settings = json.load(f)

                # Рекурсивно обновляем настройки
                self._update_settings_recursive(custom_settings, self._settings)

        except Exception as e:
            print(
                f"⚠️ Предупреждение: не удалось загрузить настройки из config.json: {e}"
            )

    def _update_settings_recursive(
        self, source: Dict[str, Any], target: Dict[str, Any]
    ) -> None:
        """
        Рекурсивное обновление настроек.

        Args:
            source: Словарь с новыми настройками
            target: Словарь с текущими настройками
        """
        for key, value in source.items():
            if (
                key in target
                and isinstance(target[key], dict)
                and isinstance(value, dict)
            ):
                # Рекурсивно обновляем вложенные словари
                self._update_settings_recursive(value, target[key])
            else:
                # Обновляем значение
                target[key] = value

    def _create_directories(self) -> None:
        """Создание необходимых директорий, если они не существуют."""
        directories = [
            self.get("DATA_DIR"),
            self.get("LOGS_DIR"),
        ]

        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Получение значения настройки по ключу.

        Args:
            key: Ключ настройки
            default: Значение по умолчанию, если ключ не найден

        Returns:
            Значение настройки или default
        """
        return self._settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """
        Установка значения настройки.

        Args:
            key: Ключ настройки
            value: Новое значение
        """
        self._settings[key] = value

    def reload(self) -> None:
        """
        Перезагрузка настроек из файлов.

        Полезно при изменении конфигурации во время выполнения.
        """
        self._initialized = False
        self._load_settings()

    def get_full_path(self, file_type: str) -> str:
        """
        Получение полного пути к файлу по типу.

        Args:
            file_type: Тип файла ("users", "portfolios", "rates", "actions_log")

        Returns:
            Полный путь к файлу

        Raises:
            ConfigurationError: Если тип файла не поддерживается
        """
        if file_type == "users":
            return str(Path(self.get("DATA_DIR")) / self.get("USERS_FILE"))
        elif file_type == "portfolios":
            return str(Path(self.get("DATA_DIR")) / self.get("PORTFOLIOS_FILE"))
        elif file_type == "rates":
            return str(Path(self.get("DATA_DIR")) / self.get("RATES_FILE"))
        elif file_type == "actions_log":
            return str(Path(self.get("LOGS_DIR")) / self.get("ACTIONS_LOG"))
        else:
            raise ConfigurationError(f"Неизвестный тип файла: {file_type}")

    def get_all_settings(self) -> Dict[str, Any]:
        """
        Получение всех настроек.

        Returns:
            Словарь со всеми настройками
        """
        return self._settings.copy()

    def validate_settings(self) -> bool:
        """
        Валидация настроек.

        Returns:
            True если настройки валидны, иначе False
        """
        try:
            # Проверяем обязательные настройки
            required_keys = ["DATA_DIR", "LOGS_DIR", "DEFAULT_BASE_CURRENCY"]

            for key in required_keys:
                if key not in self._settings:
                    return False

            # Проверяем типы значений
            if not isinstance(self.get("RATES_TTL_SECONDS"), (int, float)):
                return False

            if not isinstance(self.get("MAX_LOGIN_ATTEMPTS"), int):
                return False

            return True

        except Exception:
            return False


# Создаем глобальный экземпляр SettingsLoader
settings = SettingsLoader()
