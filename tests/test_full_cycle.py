"""Тест полного цикла работы приложения (финальная версия)"""

import os
import sys
import time

# Добавляем корень проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def generate_unique_username(base_name):
    """Генерирует уникальное имя пользователя с временной меткой"""
    timestamp = int(time.time() * 1000) % 10000
    return f"{base_name}_{timestamp}"


def test_user_registration_and_login():
    """Тест регистрации и входа пользователя"""
    from valutatrade_hub.core.usecases import authenticate_user, register_user
    from valutatrade_hub.infra.database import db

    print("\n=== Тест регистрации и входа ===")

    # Генерируем уникальное имя
    unique_username = generate_unique_username("testuser")
    print(f"Используем уникальное имя: {unique_username}")

    # Регистрация
    success, message = register_user(unique_username, "testpass123")
    assert success, f"Регистрация не удалась: {message}"
    print(f"✅ Регистрация: {message[:50]}...")

    # Аутентификация
    auth_success, user, auth_message = authenticate_user(unique_username, "testpass123")
    assert auth_success, f"Аутентификация не удалась: {auth_message}"
    assert user is not None, "Пользователь не найден"
    assert user.username == unique_username, "Неверное имя пользователя"
    print(f"✅ Аутентификация: {auth_message[:50]}...")

    # Получаем user_id
    user_id = getattr(user, "user_id", None)
    if user_id is None:
        user_id = getattr(user, "id", None)

    assert user_id is not None, "Не найден идентификатор пользователя"
    print(f"✅ Идентификатор пользователя: {user_id}")

    # Проверка, что пользователь сохранен в базе
    users = db.get_users()
    found = any(u["username"] == unique_username for u in users)
    assert found, "Пользователь не найден в базе данных"
    print("✅ Пользователь сохранен в базе данных")

    # Проверка портфеля
    from valutatrade_hub.core.usecases import get_user_portfolio

    portfolio = get_user_portfolio(user_id)
    assert portfolio is not None, "Портфель не создан"
    assert "USD" in portfolio.wallets, "USD кошелек не создан"
    print(f"✅ Портфель создан с балансом USD: {portfolio.wallets['USD'].balance}")

    print("✅ Полный цикл регистрации-входа-портфеля работает")
    return unique_username


def test_currency_exchange_rate():
    """Тест получения курса валют"""
    from valutatrade_hub.core.usecases import get_exchange_rate

    print("\n=== Тест курса валют ===")
    rate = get_exchange_rate("USD", "EUR")
    assert rate is not None, "Курс USD/EUR не получен"
    assert isinstance(rate, float), "Курс должен быть числом"
    assert rate > 0, "Курс должен быть положительным"
    print(f"✅ Курс USD/EUR получен: {rate}")


def test_database_persistence():
    """Тест сохранения данных"""
    from valutatrade_hub.infra.database import db

    print("\n=== Тест сохранения данных ===")

    # Генерируем уникальное имя
    unique_username = generate_unique_username("persistence")
    print(f"Используем уникальное имя: {unique_username}")

    # Проверяем начальное состояние
    initial_users = len(db.get_users())
    initial_portfolios = len(db.get_portfolios())
    print(
        f"Начальное состояние: {initial_users} пользователей, {initial_portfolios} портфелей"
    )

    # Создаем тестового пользователя
    from valutatrade_hub.core.usecases import register_user

    success, message = register_user(unique_username, "password123")
    assert success, f"Не удалось создать пользователя: {message}"
    print(f"✅ Создан пользователь: {unique_username}")

    # Проверяем конечное состояние
    new_users = len(db.get_users())
    new_portfolios = len(db.get_portfolios())
    print(f"Конечное состояние: {new_users} пользователей, {new_portfolios} портфелей")

    # Проверяем, что количество увеличилось
    assert (
        new_users == initial_users + 1
    ), f"Количество пользователей не увеличилось: было {initial_users}, стало {new_users}"
    assert (
        new_portfolios == initial_portfolios + 1
    ), f"Количество портфелей не увеличилось: было {initial_portfolios}, стало {new_portfolios}"
    print("✅ Данные сохраняются в базе")


def test_user_attributes():
    """Тест атрибутов пользователя"""
    print("\n=== Тест атрибутов пользователя ===")

    from valutatrade_hub.core.models import User

    # Создаем пользователя напрямую
    user = User(user_id=999, username="attr_test", password_hash="hash", salt="salt")

    # Проверяем атрибуты
    assert hasattr(user, "user_id"), "Нет атрибута user_id"
    assert user.user_id == 999, "Неверный user_id"

    # Проверяем свойство id (должно быть добавлено)
    assert hasattr(user, "id"), "Нет атрибута id"
    assert user.id == 999, f"Свойство id не возвращает user_id: {user.id}"

    print(f"✅ Атрибуты пользователя: user_id={user.user_id}, id={user.id}")


if __name__ == "__main__":
    print("🧪 ЗАПУСК ФИНАЛЬНЫХ ТЕСТОВ ПОЛНОГО ЦИКЛА")
    print("=" * 60)

    # Запускаем все тесты
    test_user_attributes()
    username1 = test_user_registration_and_login()
    test_currency_exchange_rate()
    test_database_persistence()

    print("\n" + "=" * 60)
    print("🎉 ВСЕ ТЕСТЫ ПОЛНОГО ЦИКЛА ПРОЙДЕНЫ!")
    print(f"Созданные тестовые пользователи: {username1} и другие")
    print("Система полностью работоспособна!")
