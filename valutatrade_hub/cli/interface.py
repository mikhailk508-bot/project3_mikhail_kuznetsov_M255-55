"""
CLI интерфейс для Valutatrade Hub.
"""

from ..core.usecases import (
    authenticate_user,
    buy_currency,
    create_test_data,
    get_all_rates,
    get_user_portfolio,
    register_user,
    sell_currency,
    update_exchange_rates,
)


class CLIInterface:
    """Интерфейс командной строки."""

    def __init__(self):
        self.current_user = None

    def run(self):
        """Запускает главное меню."""
        while True:
            print("\n" + "=" * 50)
            print("VALUTATRADE HUB - Главное меню")
            print("=" * 50)

            if self.current_user:
                print(f"Текущий пользователь: {self.current_user.username}")
                print("=" * 50)

            print("1) Регистрация")
            print("2) Вход")
            print("3) Покупка валюты")
            print("4) Продажа валюты")
            print("5) Показать портфель")
            print("6) Создать тестовые данные")
            print("7) Обновить курсы валют")
            print("8) Показать курсы")
            print("9) Выход")

            choice = input("\nВыберите действие (1-9): ").strip()

            if choice == "1":
                self.register()
            elif choice == "2":
                self.login()
            elif choice == "3":
                self.buy_currency()
            elif choice == "4":
                self.sell_currency()
            elif choice == "5":
                self.show_portfolio()
            elif choice == "6":
                self.create_test_data()
            elif choice == "7":
                self.update_rates_command()
            elif choice == "8":
                self.show_rates_command()
            elif choice == "9":
                print(" До свидания!")
                break
            else:
                print(" Неверный выбор. Попробуйте снова.")

    def register(self):
        """Регистрация пользователя."""
        print("\nРегистрация Регистрация нового пользователя")
        username = input("Имя пользователя: ").strip()
        password = input("Пароль: ").strip()

        success, message = register_user(username, password)
        if success:
            print(f" {message}")
        else:
            print(f" {message}")

    def login(self):
        """Вход пользователя."""
        print("\nВход Вход в систему")
        username = input("Имя пользователя: ").strip()
        password = input("Пароль: ").strip()

        success, user, message = authenticate_user(username, password)
        if success:
            self.current_user = user
            print(f" {message}")
            print(f"Добро пожаловать, {user.username}!")
        else:
            print(f" {message}")

    def buy_currency(self):
        """Покупка валюты."""
        if not self.current_user:
            print(" Сначала войдите в систему")
            return

        print("\nПокупка Покупка валюты")
        currency_code = input("Код валюты (например, EUR, BTC): ").strip().upper()
        amount = float(input("Количество: "))

        success, message = buy_currency(
            self.current_user.user_id, currency_code, amount
        )
        if success:
            print(f" {message}")
        else:
            print(f" {message}")

    def sell_currency(self):
        """Продажа валюты."""
        if not self.current_user:
            print(" Сначала войдите в систему")
            return

        print("\nПокупка Продажа валюты")
        currency_code = input("Код валюты (например, EUR, BTC): ").strip().upper()
        amount = float(input("Количество: "))

        success, message = sell_currency(
            self.current_user.user_id, currency_code, amount
        )
        if success:
            print(f" {message}")
        else:
            print(f" {message}")

    def show_portfolio(self):
        """Показывает портфель пользователя."""
        if not self.current_user:
            print(" Сначала войдите в систему")
            return

        portfolio = get_user_portfolio(self.current_user.user_id)
        if portfolio:
            print(f"\nПортфель Портфель пользователя {self.current_user.username}:")
            print(portfolio)
        else:
            print(" Портфель не найден")

    def create_test_data(self):
        """Создает тестовые данные."""
        print("\nТест Создание тестовых данных...")
        result = create_test_data()
        print(result)

    def update_rates_command(self):
        """Обновляет курсы валют."""
        print("\nОбновление Обновление курсов валют...")
        success, message = update_exchange_rates()
        if success:
            print(f" {message}")
        else:
            print(f" {message}")

    def show_rates_command(self):
        """Показывает курсы валют."""
        print("\nПортфель Актуальные курсы валют:")
        rates = get_all_rates()

        if not rates:
            print(" Курсы не найдены. Выполните обновление курсов.")
            return

        print("-" * 40)
        for pair_key, rate in sorted(rates.items()):
            print(f"{pair_key}: {rate}")
        print("-" * 40)
        print(f"Всего курсов: {len(rates)}")
