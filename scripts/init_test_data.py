#!/usr/bin/env python3
"""
Инициализация тестовых данных для приложения.
"""

import json
import os


def save_data(filename: str, data):
    """Сохранение данных в JSON файл."""
    os.makedirs("data", exist_ok=True)
    with open(f"data/{filename}", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def init_test_data():
    """Создание тестовых данных для демонстрации."""
    print("Инициализация тестовых данных...")

    # Создаем тестового пользователя
    users_data = [
        {
            "user_id": 1,
            "username": "testuser",
            # Хэш пароля "1234"
            "password_hash": (
                "03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4"
            ),
            "salt": "test_salt_123",
        }
    ]

    # Создаем тестовый портфель
    portfolios_data = [
        {
            "user_id": 1,
            "wallets": {
                "USD": {"currency_code": "USD", "balance": 10000.0},
                "BTC": {"currency_code": "BTC", "balance": 0.5},
                "EUR": {"currency_code": "EUR", "balance": 500.0},
            },
        }
    ]

    # Создаем тестовые курсы валют
    rates_data = {
        "USD_EUR": {"rate": 0.85, "updated_at": "2024-01-01T00:00:00"},
        "USD_BTC": {"rate": 0.000025, "updated_at": "2024-01-01T00:00:00"},
        "EUR_USD": {"rate": 1.18, "updated_at": "2024-01-01T00:00:00"},
        "EUR_BTC": {"rate": 0.000029, "updated_at": "2024-01-01T00:00:00"},
        "BTC_USD": {"rate": 40000.0, "updated_at": "2024-01-01T00:00:00"},
        "BTC_EUR": {"rate": 34000.0, "updated_at": "2024-01-01T00:00:00"},
        "source": "test",
        "last_refresh": "2024-01-01T00:00:00",
    }

    # Сохраняем данные
    save_data("users.json", users_data)
    save_data("portfolios.json", portfolios_data)
    save_data("rates.json", rates_data)

    print("Тестовые данные созданы:")
    print("- Логин: testuser")
    print("- Пароль: 1234")
    print("- Баланс: 10000 USD, 0.5 BTC, 500 EUR")


if __name__ == "__main__":
    init_test_data()
