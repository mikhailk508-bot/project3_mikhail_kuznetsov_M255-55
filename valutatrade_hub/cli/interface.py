"""
Интерактивный командный интерфейс (CLI) с меню.
"""

import getpass

from prettytable import PrettyTable

from ..core.usecases import PortfolioManager, RateManager, UserManager
from ..core.utils import format_currency


class InteractiveCLI:
    """Интерактивный CLI с меню."""

    def __init__(self):
        self.user_manager = UserManager()
        self.portfolio_manager = PortfolioManager()
        self.rate_manager = RateManager()
        self.running = True

    def run(self):
        """Запускает интерактивный CLI."""
        self.show_welcome()

        while self.running:
            if not self.user_manager.is_logged_in():
                self.show_main_menu()
            else:
                self.show_user_menu()

    def show_welcome(self):
        """Показывает приветственное сообщение."""
        print("\n" + "=" * 60)
        print("      ВАЛЮТНЫЙ КОШЕЛЕК - ТОРГОВАЯ ПЛАТФОРМА")
        print("=" * 60)

    def show_main_menu(self):
        """Показывает главное меню (до входа)."""
        print("\n" + "-" * 40)
        print("ГЛАВНОЕ МЕНЮ:")
        print("-" * 40)
        print("1. Регистрация")
        print("2. Вход")
        print("3. Показать курс валют")
        print("4. Справка")
        print("5. Выход")
        print("-" * 40)

        choice = input("Выберите действие (1-5): ").strip()

        if choice == "1":
            self.command_register_interactive()
        elif choice == "2":
            self.command_login_interactive()
        elif choice == "3":
            self.command_show_rates_interactive()
        elif choice == "4":
            self.command_help()
        elif choice == "5":
            print("\nДо свидания!")
            self.running = False
        else:
            print("Неверный выбор. Попробуйте снова.")

    def show_user_menu(self):
        """Показывает меню пользователя (после входа)."""
        user = self.user_manager.get_current_user()
        print(f"\n{'=' * 50}")
        print(f"ПОЛЬЗОВАТЕЛЬ: {user.username}")
        print("=" * 50)
        print("1. Показать портфель")
        print("2. Купить валюту")
        print("3. Продать валюту")
        print("4. Показать курс валют")
        print("5. Выйти из аккаунта")
        print("6. Выход из программы")
        print("-" * 50)

        choice = input("Выберите действие (1-6): ").strip()

        if choice == "1":
            self.command_show_portfolio_interactive()
        elif choice == "2":
            self.command_buy_interactive()
        elif choice == "3":
            self.command_sell_interactive()
        elif choice == "4":
            self.command_show_rates_interactive()
        elif choice == "5":
            self.command_logout()
        elif choice == "6":
            print("\nДо свидания!")
            self.running = False
        else:
            print("Неверный выбор. Попробуйте снова.")

    def get_input_with_cancel(self, prompt: str) -> str:
        """Получает ввод с возможностью отмены."""
        print(f"\n{prompt}")
        print("(введите 'назад' для возврата в меню)")
        value = input("> ").strip()

        if value.lower() in ["назад", "back", "отмена", "cancel"]:
            return None
        return value

    def command_register_interactive(self):
        """Интерактивная регистрация."""
        print("\n--- РЕГИСТРАЦИЯ ---")

        username = self.get_input_with_cancel("Введите имя пользователя:")
        if username is None:
            print("Регистрация отменена.")
            return

        password = getpass.getpass("Введите пароль: ")
        if not password:
            print("Пароль не может быть пустым.")
            return

        # Повтор пароля
        password2 = getpass.getpass("Повторите пароль: ")
        if password != password2:
            print("Пароли не совпадают!")
            return

        success, message = self.user_manager.register(username, password)
        print(f"\n{message}")

        if success:
            # Автоматический вход после регистрации
            auto_login = input("Хотите войти в систему? (да/нет): ").strip().lower()
            if auto_login in ["да", "yes", "y"]:
                self.command_login_interactive(username, password)

    def command_login_interactive(self, username=None, password=None):
        """Интерактивный вход."""
        print("\n--- ВХОД В СИСТЕМУ ---")

        if username is None:
            username = self.get_input_with_cancel("Введите имя пользователя:")
            if username is None:
                print("Вход отменен.")
                return

        if password is None:
            password = getpass.getpass("Введите пароль: ")
            if not password:
                print("Пароль не может быть пустым.")
                return

        success, message = self.user_manager.login(username, password)
        print(f"\n{message}")

    def command_logout(self):
        """Выход из системы."""
        if self.user_manager.is_logged_in():
            self.user_manager.logout()
            print("Вы вышли из системы.")
        else:
            print("Вы не вошли в систему.")

    def command_show_portfolio_interactive(self):
        """Интерактивный показ портфеля."""
        if not self.user_manager.is_logged_in():
            print("Ошибка: Сначала выполните вход")
            return

        user = self.user_manager.get_current_user()
        portfolio = self.portfolio_manager.get_portfolio(user.user_id)

        if not portfolio or not portfolio.wallets:
            print(f"\nПортфель пользователя '{user.username}' пуст")
            return

        # Спрашиваем базовую валюту
        print("\n--- ВАШ ПОРТФЕЛЬ ---")
        base_currency = (
            input("Введите базовую валюту для расчета (по умолчанию USD): ")
            .strip()
            .upper()
        )
        if not base_currency:
            base_currency = "USD"

        # Получаем курсы
        #        rates = self.rate_manager.get_all_rates()

        # Создаем таблицу
        table = PrettyTable()
        table.field_names = ["Валюта", "Баланс", f"Стоимость в {base_currency}"]
        table.align["Валюта"] = "l"
        table.align["Баланс"] = "r"
        table.align[f"Стоимость в {base_currency}"] = "r"

        total_value = 0

        for currency, wallet in portfolio.wallets.items():
            balance = wallet.balance

            if currency == base_currency:
                value_in_base = balance
            else:
                rate = self.rate_manager.get_rate(currency, base_currency)
                if rate:
                    value_in_base = balance * rate
                else:
                    value_in_base = balance

            total_value += value_in_base

            # Форматируем вывод
            if currency == "BTC":
                balance_str = f"{balance:.8f}"
            else:
                balance_str = f"{balance:,.2f}"

            table.add_row(
                [currency, balance_str, format_currency(value_in_base, base_currency)]
            )

        print(f"\nПортфель пользователя '{user.username}' (база: {base_currency}):")
        print(table)
        print(f"\nИТОГО: {format_currency(total_value, base_currency)}")

        # Ждем нажатия Enter
        input("\nНажмите Enter для продолжения...")

    def command_buy_interactive(self):
        """Интерактивная покупка валюты."""
        if not self.user_manager.is_logged_in():
            print("Ошибка: Сначала выполните вход")
            return

        print("\n--- ПОКУПКА ВАЛЮТЫ ---")

        # Выбор валюты
        currency = self.get_input_with_cancel(
            "Введите код валюты для покупки (например, BTC, EUR):"
        )
        if currency is None:
            print("Покупка отменена.")
            return

        # Проверяем курс
        rate = self.rate_manager.get_rate(currency, "USD")
        if not rate:
            print(f"Не удалось получить курс для {currency}→USD")
            return

        print(f"\nТекущий курс: 1 {currency} = {rate:.2f} USD")

        # Ввод количества
        amount_str = input(f"Введите количество {currency} для покупки: ").strip()
        if not amount_str:
            print("Количество не указано.")
            return

        try:
            amount = float(amount_str)
        except ValueError:
            print("Некорректное количество. Введите число.")
            return

        if amount <= 0:
            print("Количество должно быть положительным.")
            return

        # Подтверждение
        cost_usd = amount * rate
        print(f"\nВы покупаете {amount} {currency}")
        print(f"Стоимость: {format_currency(cost_usd)}")

        confirm = input("Подтвердить покупку? (да/нет): ").strip().lower()
        if confirm not in ["да", "yes", "y"]:
            print("Покупка отменена.")
            return

        # Выполняем покупку
        user = self.user_manager.get_current_user()
        success, message = self.portfolio_manager.buy_currency(
            user.user_id, currency, amount, rate
        )

        if success:
            print("\nПокупка выполнена успешно!")
            print(f"Куплено: {amount} {currency}")
            print(f"Стоимость: {format_currency(cost_usd)}")
        else:
            print(f"\nОшибка: {message}")

        input("\nНажмите Enter для продолжения...")

    def command_sell_interactive(self):
        """Интерактивная продажа валюты."""
        if not self.user_manager.is_logged_in():
            print("Ошибка: Сначала выполните вход")
            return

        print("\n--- ПРОДАЖА ВАЛЮТЫ ---")

        user = self.user_manager.get_current_user()
        portfolio = self.portfolio_manager.get_portfolio(user.user_id)

        if not portfolio or not portfolio.wallets:
            print("У вас нет валюты для продажи.")
            return

        # Показываем доступные валюты
        print("\nДоступные валюты для продажи:")
        for i, (currency, wallet) in enumerate(portfolio.wallets.items(), 1):
            print(f"{i}. {currency}: {wallet.balance}")

        # Выбор валюты
        currency = self.get_input_with_cancel("\nВведите код валюты для продажи:")
        if currency is None:
            print("Продажа отменена.")
            return

        # Проверяем наличие валюты
        wallet = portfolio.get_wallet(currency)
        if not wallet:
            print(f"У вас нет валюты {currency}.")
            return

        # Проверяем курс
        rate = self.rate_manager.get_rate(currency, "USD")
        if not rate:
            print(f"Не удалось получить курс для {currency}→USD")
            return

        print(f"\nТекущий курс: 1 {currency} = {rate:.2f} USD")
        print(f"Доступно для продажи: {wallet.balance} {currency}")

        # Ввод количества
        amount_str = input(f"Введите количество {currency} для продажи: ").strip()
        if not amount_str:
            print("Количество не указано.")
            return

        try:
            amount = float(amount_str)
        except ValueError:
            print("Некорректное количество. Введите число.")
            return

        if amount <= 0:
            print("Количество должно быть положительным.")
            return

        if amount > wallet.balance:
            print(f"Недостаточно средств. Доступно: {wallet.balance} {currency}")
            return

        # Подтверждение
        revenue_usd = amount * rate
        print(f"\nВы продаете {amount} {currency}")
        print(f"Выручка: {format_currency(revenue_usd)}")

        confirm = input("Подтвердить продажу? (да/нет): ").strip().lower()
        if confirm not in ["да", "yes", "y"]:
            print("Продажа отменена.")
            return

        # Выполняем продажу
        success, message = self.portfolio_manager.sell_currency(
            user.user_id, currency, amount
        )

        if success:
            print("\nПродажа выполнена успешно!")
            print(f"Продано: {amount} {currency}")
            print(f"Выручка: {format_currency(revenue_usd)}")
        else:
            print(f"\nОшибка: {message}")

        input("\nНажмите Enter для продолжения...")

    def command_show_rates_interactive(self):
        """Показывает курсы валют."""
        print("\n--- КУРСЫ ВАЛЮТ ---")

        rates = self.rate_manager.get_all_rates()

        table = PrettyTable()
        table.field_names = ["Пара", "Курс", "Обновлено"]
        table.align["Пара"] = "l"
        table.align["Курс"] = "r"
        table.align["Обновлено"] = "l"

        for key, value in rates.items():
            if key in ["source", "last_refresh"]:
                continue

            if isinstance(value, dict):
                rate = value.get("rate", "N/A")
                updated = value.get("updated_at", "N/A")

                # Красиво форматируем валютную пару
                from_curr, to_curr = key.split("_")
                pair = f"{from_curr} → {to_curr}"

                table.add_row([pair, f"{rate:.6f}", updated])

        print(table)

        # Источник и время обновления
        source = rates.get("source", "Неизвестно")
        last_refresh = rates.get("last_refresh", "Неизвестно")
        print(f"\nИсточник: {source}")
        print(f"Последнее обновление: {last_refresh}")

        input("\nНажмите Enter для продолжения...")

    def command_help(self):
        """Показывает справку."""
        help_text = """
СПРАВКА ПО ПРОГРАММЕ:

ОСНОВНЫЕ ВОЗМОЖНОСТИ:
1. Регистрация и вход в систему
2. Управление валютным портфелем
3. Покупка и продажа валют
4. Отслеживание курсов валют

ВАЛЮТЫ:
- Поддерживаются основные валюты: USD, EUR, RUB
- Криптовалюты: BTC, ETH
- Можно добавлять любые валюты

БЕЗОПАСНОСТЬ:
- Пароли хранятся в зашифрованном виде
- Каждому пользователю своя соль для хеширования
- Все данные сохраняются локально

УПРАВЛЕНИЕ:
- В любой момент можно вернуться в меню
- Все изменения сохраняются автоматически
- История операций ведется в JSON файлах

ДОСТУПНЫЕ КОМАНДЫ:
Смотрите меню для доступных действий.
"""
        print(help_text)
        input("\nНажмите Enter для продолжения...")


def main():
    """Главная функция CLI."""
    cli = InteractiveCLI()
    cli.run()


if __name__ == "__main__":
    main()
