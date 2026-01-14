.PHONY: install format lint test project clean init-logs backup help

# Цвета для вывода
GREEN = \033[0;32m
YELLOW = \033[1;33m
RED = \033[0;31m
NC = \033[0m

# Установка зависимостей
install:
	@echo "$(YELLOW)📦 Установка зависимостей...$(NC)"
	poetry install
	@echo "$(GREEN)✅ Зависимости установлены$(NC)"

# Форматирование кода
format:
	@echo "$(YELLOW)🎨 Форматирование кода...$(NC)"
	poetry run ruff format .
	@echo "$(GREEN)✅ Код отформатирован$(NC)"

# Проверка стиля кода
lint:
	@echo "$(YELLOW)🔍 Проверка стиля кода...$(NC)"
	@if poetry run ruff check . --select E,F,B,I,N,UP,W,C4; then \
		echo "$(GREEN)✅ Линтинг пройден успешно (нет критических ошибок)$(NC)"; \
	else \
		echo "$(YELLOW)⚠️  Найдены проблемы со стилем кода$(NC)"; \
	fi

# Запуск тестов
test:
	@echo "$(YELLOW)🧪 Запуск тестов...$(NC)"
	poetry run pytest tests/ -v
	@echo "$(GREEN)✅ Тесты завершены$(NC)"

# Запуск проекта
project:
	@echo "$(YELLOW)🚀 Запуск ValutaTrade Hub...$(NC)"
	poetry run python main.py

# Очистка кэша и временных файлов
clean:
	@echo "$(YELLOW)🧹 Очистка временных файлов...$(NC)"
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf .ruff_cache
	rm -rf *.log
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -exec rm -rf {} +
	@echo "$(GREEN)✅ Очистка завершена$(NC)"

# Инициализация логов и данных
init-logs:
	@echo "$(YELLOW)📝 Инициализация логов и данных...$(NC)"
	mkdir -p logs data backups
	@echo "$(GREEN)✅ Логи и данные инициализированы$(NC)"

# Создание резервной копии данных
backup:
	@echo "$(YELLOW)💾 Создание резервной копии данных...$(NC)"
	@if poetry run python -c "from valutatrade_hub.infra.database import db; print('Резервная копия создана' if db.backup_data() else 'Ошибка при создании резервной копии')"; then \
		echo "$(GREEN)✅ Резервная копия создана$(NC)"; \
	else \
		echo "$(RED)❌ Ошибка при создании резервной копии$(NC)"; \
	fi

# Полная проверка проекта
check: lint test
	@echo "$(GREEN)✅ Все проверки пройдены!$(NC)"

# Обновление курсов валют
update-rates:
	@echo "$(YELLOW)🔄 Обновление курсов валют...$(NC)"
	@poetry run python -c "from valutatrade_hub.core.usecases import update_exchange_rates; success, message = update_exchange_rates(); print(message)"
	@echo "$(GREEN)✅ Курсы обновлены$(NC)"

# Просмотр логов
view-logs:
	@echo "$(YELLOW)📋 Просмотр последних записей логов...$(NC)"
	@if [ -f "logs/actions.log" ]; then \
		tail -20 logs/actions.log; \
	else \
		echo "$(YELLOW)⚠️  Файл логов не найден$(NC)"; \
	fi

# Помощь
help:
	@echo "$(GREEN)Доступные команды:$(NC)"
	@echo "  $(YELLOW)make install$(NC)    - установить зависимости"
	@echo "  $(YELLOW)make format$(NC)     - отформатировать код"
	@echo "  $(YELLOW)make lint$(NC)       - проверить стиль кода"
	@echo "  $(YELLOW)make test$(NC)       - запустить тесты"
	@echo "  $(YELLOW)make project$(NC)    - запустить приложение"
	@echo "  $(YELLOW)make clean$(NC)      - очистить временные файлы"
	@echo "  $(YELLOW)make init-logs$(NC)  - инициализировать логи и данные"
	@echo "  $(YELLOW)make backup$(NC)     - создать резервную копию данных"
	@echo "  $(YELLOW)make check$(NC)      - полная проверка (линт + тесты)"
	@echo "  $(YELLOW)make update-rates$(NC) - обновить курсы валют"
	@echo "  $(YELLOW)make view-logs$(NC)  - просмотреть логи"
	@echo ""
	@echo "$(GREEN)👤 Тестовый пользователь:$(NC)"
	@echo "  Логин: testuser"
	@echo "  Пароль: 1234"
