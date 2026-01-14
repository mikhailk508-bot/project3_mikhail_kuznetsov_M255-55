#!/usr/bin/env python3
"""
Главный файл приложения ValutaTrade Hub.
Версия 3.0 с расширенной архитектурой.

Реализовано:
1. Иерархия валют с наследованием и полиморфизмом
2. Пользовательские исключения с понятными сообщениями
3. Паттерн Singleton для настроек и базы данных
4. Декоратор @log_action для логирования операций
5. Обновленная бизнес-логика с обработкой исключений
6. Расширенный CLI интерфейс
"""

import os
import sys

# Добавляем текущую директорию в путь Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def check_dependencies() -> bool:
    """
    Проверка необходимых зависимостей.

    Returns:
        True если все зависимости установлены, иначе False
    """
    required_packages = ["prettytable", "tomli"]
    missing_packages = []

    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        print("❌ Отсутствуют необходимые зависимости:")
        for package in missing_packages:
            print(f"   • {package}")
        print("\n💡 Установите зависимости командой:")
        print("   poetry install")
        return False

    return True


def initialize_application() -> bool:
    """
    Инициализация приложения.

    Returns:
        True если инициализация успешна, иначе False
    """
    try:
        # Инициализируем логирование
        # Инициализируем настройки
        from valutatrade_hub.infra.settings import settings
        from valutatrade_hub.logging_config import logger

        # Проверяем настройки
        if not settings.validate_settings():
            logger.warning("Некоторые настройки могут быть некорректными")

        # Инициализируем базу данных

        # Создаем тестовые данные, если их нет
        from valutatrade_hub.core.usecases import create_test_data

        create_test_data()

        # Обновляем курсы валют при первом запуске
        from valutatrade_hub.core.usecases import update_exchange_rates

        update_exchange_rates()

        logger.info("Приложение ValutaTrade Hub успешно инициализировано")

        # Выводим информацию о настройках
        app_name = settings.get("APP_NAME", "ValutaTrade Hub")
        app_version = settings.get("APP_VERSION", "3.0")

        print(f"✅ {app_name} v{app_version} инициализирован")
        print(f"📁 Данные: {settings.get('DATA_DIR')}")
        print(f"📝 Логи: {settings.get('LOGS_DIR')}")

        return True

    except Exception as e:
        print(f"❌ Ошибка при инициализации приложения: {e}")
        return False


def main() -> None:
    """Основная функция приложения."""
    print("=" * 60)
    print("       VALUTATRADE HUB - ВАЛЮТНЫЙ КОШЕЛЕК")
    print("               Версия 3.0")
    print("=" * 60)

    # Проверяем зависимости
    if not check_dependencies():
        sys.exit(1)

    # Инициализируем приложение
    if not initialize_application():
        print("❌ Не удалось инициализировать приложение")
        sys.exit(1)

    # Запускаем CLI интерфейс
    try:
        from valutatrade_hub.cli.interface import main as cli_main

        cli_main()
    except KeyboardInterrupt:
        print("\n\n👋 Программа завершена пользователем")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Критическая ошибка при запуске CLI: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
