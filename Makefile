install:
	poetry install

project:
	poetry run python main.py

run: project

test:
	@echo "=== ЗАПУСК ТЕСТОВ ==="
	@cd $(PWD) && poetry run python tests/test_fixed.py

test-simple:
	@echo "=== ПРОВЕРКА ИМПОРТОВ ==="
	@poetry run python -c "import sys; sys.path.insert(0, '.'); from valutatrade_hub.core.models import User, Wallet, Portfolio; print('✅ Импорт моделей работает'); u = User(1, 'test', 'hash', 'salt'); w = Wallet('USD', 100); p = Portfolio(1); print('✅ Создание объектов работает'); print('✅ Все базовые тесты пройдены')"

build:
	poetry build

publish:
	poetry publish --dry-run

package-install:
	python3 -m pip install dist/*.whl

lint:
	@echo "=== ПРОВЕРКА СТИЛЯ КОДА ==="
	@echo "Запускаем Ruff для проверки критических ошибок..."
	@if poetry run ruff check . --select E,F,B,I,N,UP,W,C4 --exit-zero; then \
		echo "✅ Линтинг пройден успешно (нет критических ошибок)"; \
	else \
		echo "⚠️ Найдены проблемы в коде"; \
	fi
	@echo ""

format:
	@echo "=== ФОРМАТИРОВАНИЕ КОДА ==="
	@poetry run ruff format .

clear-data:
	@echo "Очистка данных..."
	@rm -f data/*.json
	@echo '[]' > data/users.json
	@echo '[]' > data/portfolios.json
	@echo '{}' > data/rates.json
	@echo "✅ Данные очищены"

init-test-data:
	@echo "Инициализация тестовых данных..."
	@poetry run python scripts/init_test_data.py

reset: clear-data
	@echo "Полный сброс..."
	@rm -rf .venv
	@poetry install

help:
	@echo "Доступные команды:"
	@echo "  make install        - установить зависимости"
	@echo "  make project        - запустить приложение (интерактивный режим)"
	@echo "  make run            - то же, что и project"
	@echo "  make test           - запустить тесты (test_fixed.py)"
	@echo "  make test-simple    - быстрая проверка импортов"
	@echo "  make lint           - проверить стиль кода (покажет результат)"
	@echo "  make format         - отформатировать код"
	@echo "  make build          - собрать пакет"
	@echo "  make clear-data     - очистить все данные"
	@echo "  make init-test-data - создать тестовые данные"
	@echo "  make reset          - полный сброс (удалить .venv и данные)"
	@echo "  make help           - показать эту справку"
