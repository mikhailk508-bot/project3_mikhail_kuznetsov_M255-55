#!/usr/bin/env python3
"""
Главный модуль приложения Valutatrade Hub.
Запускает CLI интерфейс.
"""

import os
import sys

# Добавляем текущую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Точка входа в приложение."""
    print("=" * 60)
    print(" VALUTATRADE HUB - Торговая платформа")
    print("=" * 60)
    print(" Возможности:")
    print("  • Регистрация и аутентификация пользователей")
    print("  • Покупка и продажа валют (фиатных и крипто)")
    print("  • Управление портфелем")
    print("  • Получение актуальных курсов валют")
    print("  • Создание тестовых данных")
    print("=" * 60)

    try:
        from valutatrade_hub.cli.interface import CLIInterface

        cli = CLIInterface()
        cli.run()
    except Exception as e:
        print(f"\n❌ Критическая ошибка при запуске: {e}")
        print("💡 Попробуйте удалить папку __pycache__ и перезапустить")
        import traceback

        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
