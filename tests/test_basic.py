"""Базовые тесты проекта ValutaTrade Hub"""

import os
import sys

# Добавляем корень проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_imports():
    """Тест импортов основных модулей"""
    # Проверяем, что можем импортировать основные модули
    import valutatrade_hub.core.currencies
    import valutatrade_hub.core.exceptions
    import valutatrade_hub.core.models
    import valutatrade_hub.core.usecases
    import valutatrade_hub.core.utils
    import valutatrade_hub.infra.database
    import valutatrade_hub.infra.settings

    assert valutatrade_hub.core.currencies is not None
    assert valutatrade_hub.core.exceptions is not None
    assert valutatrade_hub.core.models is not None
    assert valutatrade_hub.core.usecases is not None
    assert valutatrade_hub.core.utils is not None
    assert valutatrade_hub.infra.settings is not None
    assert valutatrade_hub.infra.database is not None

    print("✅ Все основные модули импортируются")


def test_exceptions():
    """Тест исключений"""
    from valutatrade_hub.core.exceptions import ValutaTradeError

    error = ValutaTradeError("Тест")
    assert str(error) == "Тест"
    print("✅ Исключения работают")


def test_currency_classes():
    """Тест классов валют"""
    from valutatrade_hub.core.currencies import CryptoCurrency, FiatCurrency

    usd = FiatCurrency("Доллар США", "USD", "США")
    assert usd.code == "USD"
    assert usd.name == "Доллар США"

    btc = CryptoCurrency("Bitcoin", "BTC", "SHA-256")
    assert btc.code == "BTC"
    assert btc.name == "Bitcoin"

    print("✅ Классы валют работают")
