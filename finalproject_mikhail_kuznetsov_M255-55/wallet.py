"""Основной модуль кошелька."""


class Wallet:
    """Класс для управления валютным кошельком."""
    
    def __init__(self):
        """Инициализация кошелька."""
        self.balance = {}
    
    def __str__(self):
        """Строковое представление кошелька."""
        return f"Wallet with currencies: {self.balance}"