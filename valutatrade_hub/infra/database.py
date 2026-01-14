"""
Модуль DatabaseManager - Singleton для управления JSON-хранилищем.

Реализует абстракцию над файловым хранилищем JSON с гарантией
атомарности операций и потокобезопасности.
"""

import json
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from valutatrade_hub.core.exceptions import DatabaseError
from valutatrade_hub.infra.settings import settings


class DatabaseManager:
    """
    Singleton класс для управления JSON-хранилищем данных.

    Обеспечивает:
    - Атомарные операции чтения/записи
    - Потокобезопасность (thread-safe)
    - Единую точку доступа к данным
    - Валидацию и обработку ошибок
    """

    _instance: Optional["DatabaseManager"] = None
    _lock = threading.Lock()  # Блокировка для потокобезопасности

    def __new__(cls):
        """
        Реализация паттерна Singleton через __new__.

        Выбран этот подход, так как он прост, понятен и эффективен
        для управления доступом к файловой системе.
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """Инициализация менеджера базы данных."""
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self._cache = {}  # Простой кеш для часто используемых данных

    def _read_file(self, file_type: str) -> Any:
        """
        Чтение данных из файла.

        Args:
            file_type: Тип файла ("users", "portfolios", "rates")

        Returns:
            Данные из файла

        Raises:
            DatabaseError: При ошибке чтения или парсинга JSON
        """
        file_path = settings.get_full_path(file_type)

        try:
            # Если файл не существует, возвращаем значение по умолчанию
            if not Path(file_path).exists():
                return self._get_default_data(file_type)

            # Читаем файл
            with open(file_path, encoding="utf-8") as f:
                data = json.load(f)

            # Кешируем результат
            self._cache[file_type] = data

            return data

        except json.JSONDecodeError as e:
            raise DatabaseError(f"Ошибка парсинга JSON в файле {file_type}: {e}") from e
        except OSError as e:
            raise DatabaseError(f"Ошибка чтения файла {file_type}: {e}") from e
        except Exception as e:
            raise DatabaseError(
                f"Неизвестная ошибка при чтении {file_type}: {e}"
            ) from e

    def _write_file(self, file_type: str, data: Any) -> None:
        """
        Запись данных в файл.

        Args:
            file_type: Тип файла
            data: Данные для записи

        Raises:
            DatabaseError: При ошибке записи
        """
        file_path = settings.get_full_path(file_type)

        try:
            # Создаем директорию, если её нет
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)

            # Записываем данные с красивым форматированием
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            # Обновляем кеш
            self._cache[file_type] = data

        except OSError as e:
            raise DatabaseError(f"Ошибка записи в файл {file_type}: {e}") from e
        except Exception as e:
            raise DatabaseError(
                f"Неизвестная ошибка при записи {file_type}: {e}"
            ) from e

    def _get_default_data(self, file_type: str) -> Any:
        """
        Возвращает данные по умолчанию для типа файла.

        Args:
            file_type: Тип файла

        Returns:
            Данные по умолчанию
        """
        if file_type == "users":
            return []
        elif file_type == "portfolios":
            return []
        elif file_type == "rates":
            return {
                "updated_at": datetime.utcnow().isoformat() + "Z",
                "rates": {
                    "USD_EUR": {
                        "rate": 0.85,
                        "updated": datetime.utcnow().isoformat() + "Z",
                    },
                    "EUR_USD": {
                        "rate": 1.18,
                        "updated": datetime.utcnow().isoformat() + "Z",
                    },
                    "USD_BTC": {
                        "rate": 0.000025,
                        "updated": datetime.utcnow().isoformat() + "Z",
                    },
                    "BTC_USD": {
                        "rate": 40000.0,
                        "updated": datetime.utcnow().isoformat() + "Z",
                    },
                    "USD_ETH": {
                        "rate": 0.0004,
                        "updated": datetime.utcnow().isoformat() + "Z",
                    },
                    "ETH_USD": {
                        "rate": 2500.0,
                        "updated": datetime.utcnow().isoformat() + "Z",
                    },
                },
            }
        else:
            return None

    def get_users(self) -> List[Dict[str, Any]]:
        """
        Получение списка пользователей.

        Returns:
            Список словарей с данными пользователей
        """
        with self._lock:
            return self._read_file("users")

    def save_users(self, users: List[Dict[str, Any]]) -> None:
        """
        Сохранение списка пользователей.

        Args:
            users: Список словарей с данными пользователей
        """
        with self._lock:
            self._write_file("users", users)

    def get_portfolios(self) -> List[Dict[str, Any]]:
        """
        Получение списка портфелей.

        Returns:
            Список словарей с данными портфелей
        """
        with self._lock:
            return self._read_file("portfolios")

    def save_portfolios(self, portfolios: List[Dict[str, Any]]) -> None:
        """
        Сохранение списка портфелей.

        Args:
            portfolios: Список словарей с данными портфелей
        """
        with self._lock:
            self._write_file("portfolios", portfolios)

    def get_rates(self) -> Dict[str, Any]:
        """
        Получение курсов валют.

        Returns:
            Словарь с курсами валют
        """
        with self._lock:
            return self._read_file("rates")

    def save_rates(self, rates: Dict[str, Any]) -> None:
        """
        Сохранение курсов валют.

        Args:
            rates: Словарь с курсами валют
        """
        with self._lock:
            self._write_file("rates", rates)

    def atomic_update(self, file_type: str, update_func: Callable[[Any], Any]) -> Any:
        """
        Атомарное обновление данных.

        Выполняет чтение, модификацию и запись данных в атомарной операции.

        Args:
            file_type: Тип файла ("users", "portfolios", "rates")
            update_func: Функция, принимающая текущие данные и возвращающая обновленные

        Returns:
            Результат выполнения update_func
        """
        with self._lock:
            # Читаем текущие данные
            data = self._read_file(file_type)

            # Применяем функцию обновления
            updated_data = update_func(data)

            # Сохраняем обновленные данные
            self._write_file(file_type, updated_data)

            return updated_data

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Поиск пользователя по ID.

        Args:
            user_id: ID пользователя

        Returns:
            Данные пользователя или None
        """
        users = self.get_users()
        for user in users:
            if user.get("user_id") == user_id:
                return user
        return None

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Поиск пользователя по имени.

        Args:
            username: Имя пользователя

        Returns:
            Данные пользователя или None
        """
        users = self.get_users()
        for user in users:
            if user.get("username") == username:
                return user
        return None

    def get_portfolio_by_user_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Поиск портфеля по ID пользователя.

        Args:
            user_id: ID пользователя

        Returns:
            Данные портфеля или None
        """
        portfolios = self.get_portfolios()
        for portfolio in portfolios:
            if portfolio.get("user_id") == user_id:
                return portfolio
        return None

    def clear_cache(self) -> None:
        """Очистка кеша."""
        self._cache.clear()

    def backup_data(self, backup_dir: str = "backups") -> bool:
        """
        Создание резервной копии данных.

        Args:
            backup_dir: Директория для резервных копий

        Returns:
            True если успешно, иначе False
        """
        try:
            backup_path = Path(settings.get("BASE_DIR")) / backup_dir
            backup_path.mkdir(parents=True, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            # Копируем файлы данных
            data_files = ["users", "portfolios", "rates"]

            for file_type in data_files:
                source_path = Path(settings.get_full_path(file_type))
                if source_path.exists():
                    backup_file = backup_path / f"{file_type}_{timestamp}.json"
                    import shutil

                    shutil.copy2(source_path, backup_file)

            return True

        except Exception as e:
            print(f"⚠️ Ошибка при создании резервной копии: {e}")
            return False


# Создаем глобальный экземпляр DatabaseManager
db = DatabaseManager()
