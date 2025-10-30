# TODO v2: TTRPG MD→LaTeX→PDF Converter - Production-Ready Development Plan

> Профессиональный план разработки системы конвертации TTRPG книг с четкими критериями качества, реалистичными оценками и практическими примерами

**Версия:** 2.2
**Дата создания:** 2025-10-30
**Последнее обновление:** 2025-10-30 (Quick Wins завершены!)
**Базовые технологии:** Python 3.8+, Docker, Ollama (gemma3:27b), XeLaTeX
**Реалистичная оценка:** 6-9 недель (1-2 разработчика)
**Текущий прогресс:** ~80% базового функционала, все критичные баги исправлены
**Последний коммит:** `3055d24 - fix: Critical issues from CODE_AUDIT - Quick Wins (QW-1 to QW-9)`

---

## 📋 Definition of Done & Ready

### Definition of Done (DoD) для КАЖДОЙ задачи:

- ✅ **Код реализован** и соответствует требованиям
- ✅ **Тесты написаны** (unit для логики, integration для pipeline)
- ✅ **Документация обновлена** (README, docstrings, комментарии)
- ✅ **Makefile команды** добавлены/обновлены (если применимо)
- ✅ **Проверка на примере** - сборка `input_md/PointsOfLight-00.md` успешна
- ✅ **Логи корректны** - артефакты в `build/` формируются правильно
- ✅ **Code review** пройден (если работаете в команде)
- ✅ **Коммит сделан** с понятным сообщением

### Definition of Ready (DoR) перед началом задачи:

- 📌 **Цель понятна** - знаете что и зачем делаете
- 📌 **Критерии приемки определены** - знаете когда задача завершена
- 📌 **Входы/выходы известны** - что принимает модуль, что возвращает
- 📌 **Тестовые данные доступны** - есть примеры для проверки
- 📌 **Зависимости решены** - предыдущие задачи выполнены (если есть)

### Критерии качества кода:

- **Type hints** для всех публичных функций
- **Docstrings** в Google style для классов и функций
- **Логирование** на уровне INFO для важных операций, DEBUG для деталей
- **Обработка ошибок** с понятными сообщениями
- **Тестовое покрытие** ≥70% для критичной логики

---

## 🎯 Общая Архитектура

```
┌──────────────┐
│  Markdown    │
│  Files       │
└──────┬───────┘
       │
       ↓
┌──────────────────────┐
│  Validation Phase    │  ← Правила + LLM
│  (validator/)        │
└──────┬───────────────┘
       │ validation_report.json
       ↓
┌──────────────────────┐
│  Conversion Phase    │  ← Hybrid (Templates + LLM)
│  (converter/)        │
└──────┬───────────────┘
       │ LaTeX fragments
       ↓
┌──────────────────────┐
│  Assembly Phase      │  ← Merge + Template
│  (build.py)          │
└──────┬───────────────┘
       │ main.tex
       ↓
┌──────────────────────┐
│  Compilation Phase   │  ← XeLaTeX (Docker)
│  (Docker)            │
└──────┬───────────────┘
       │
       ↓
┌──────────────┐
│  PDF Output  │
└──────────────┘
```

---

## 📊 ТЕКУЩЕЕ СОСТОЯНИЕ ПРОЕКТА (2025-10-30)

### ✅ ЧТО УЖЕ РАБОТАЕТ

#### Фаза 0: Инициализация — 100% ✅
- ✅ Git репозиторий инициализирован
- ✅ Структура директорий создана (converter/, validator/, tests/, templates/, input_md/)
- ✅ pyproject.toml с зависимостями
- ✅ .env конфигурация (YAML формат)
- ✅ Makefile с командами (install, validate, build, clean, test, logs)
- ✅ Базовая документация (README.md, CLAUDE.md)
- ✅ .gitignore настроен

#### Фаза 1: Ollama Client + Configuration — 95% ✅
**Что работает:**
- ✅ ConfigLoader читает YAML из `.env`
- ✅ ConfigLoader.get() с dot notation (api.url, validation.enabled)
- ✅ OllamaClient работает, отправляет запросы
- ✅ Health check реализован
- ✅ Статистика (request_count, total_tokens)
- ✅ **Retry логика с exponential backoff (1s, 2s, 4s)** ← QW-7 ✅
- ✅ **timeout=120s из конфига** ← QW-7 ✅
- ✅ Счетчик failed_requests
- ✅ Логирование всех попыток

**Осталось (низкий приоритет):**
- ❌ Переопределение через env переменные (OLLAMA_URL, OLLAMA_MODEL)
- ❌ Валидация обязательных полей конфига

#### Фаза 2: Валидация Markdown — 100% ✅
**Что работает:**
- ✅ Все правила валидации реализованы:
  - ✅ check_header_hierarchy
  - ✅ check_hex_codes (с детекцией дубликатов)
  - ✅ check_table_structure
  - ✅ check_dice_notation
  - ✅ check_stat_block_completeness (с поддержкой кириллицы) ← QW-8 ✅
- ✅ CLI скрипт validate.py с аргументами
- ✅ JSON отчеты (build/validation_report.json)
- ✅ Console summary с эмоджи
- ✅ LLM-валидация таблиц (опционально через --llm) ← QW-5 ✅
- ✅ ValidationReport с метриками
- ✅ **Детектор таблиц игнорирует код-блоки** ← QW-9 ✅
- ✅ **Поддержка кириллицы в стат-блоках** ← QW-8 ✅
- ✅ **Синхронизированные suggestions** ← QW-5 ✅
- ✅ **Правильный счетчик files_validated** ← QW-6 ✅

#### Фаза 3: Базовая Конвертация MD→LaTeX — 90% ✅
**Что работает:**
- ✅ MDtoLaTeXConverter реализован
- ✅ Разбиение на чанки по символам
- ✅ Вызов LLM для конвертации
- ✅ **Автофикс таблиц (игнорирует код-блоки)** ← QW-9 ✅
- ✅ Fallback конвертация (_basic_convert)
- ✅ **Унифицированные артефакты (output.tex)** ← QW-1 ✅
- ✅ **Файловое логирование (build/logs/converter.log)** ← QW-2 ✅
- ✅ **Универсальная очистка LLM ответов** ← QW-4 ✅
- ✅ **Использование system_prompt из конфига** ← QW-3 ✅
- ✅ build.py собирает PDF end-to-end:
  - Конвертирует MD → отдельные chapter_XX.tex
  - Создает output.tex с \input{output/chapter_XX.tex}
  - Компилирует XeLaTeX (Docker или локально)
  - Генерирует build/output.pdf (46KB, работает!)

**Осталось (средний приоритет):**
- ⏳ **Постобработка LaTeX**: экранирование спецсимволов, нормализация
- ⏳ **Кэширование LLM**: conversion_cache не используется
- ⏳ **Гибридная конвертация**: AST вместо символьного разбиения

### 🎯 СЛЕДУЮЩИЕ ЭТАПЫ

После успешного завершения всех Quick Wins, остаются работы среднего и низкого приоритета:

---

## ✅ QUICK WINS — Критичные Исправления (ЗАВЕРШЕНО!)

**Приоритет:** КРИТИЧЕСКИЙ
**Время:** 2-3 часа
**Цель:** Устранить баги, мешающие стабильной работе

### QW-1: Унифицировать артефакты сборки ✅

**Проблема:**
```python
# build.py:163 создает:
main_tex = build_dir / 'main.tex'

# docker-compose.yml ожидает:
xelatex ./build/output.tex

# Конфликт!
```

**Решение:**
- [ ] В build.py изменить `main_tex` на `output_tex`
- [ ] Проверить docker-compose.yml и Makefile синхронизированы
- [ ] Обновить README.md

**Файлы:** build.py:163, docker-compose.yml:13

---

### QW-2: Включить файловое логирование ✅

**Проблема:**
- Логи только в консоль
- Makefile команда `make logs` ожидает `build/logs/converter.log`
- .env конфигурирует `logging.file`, но не используется

**Решение:**
- [ ] Создать helper `setup_logging(config)` в converter/
- [ ] Добавить RotatingFileHandler
- [ ] Использовать в build.py и validate.py
- [ ] Проверить `make logs` работает

**Файлы:** build.py:11-16, validate.py:10-14, новый converter/logging_setup.py

---

### QW-3: Использовать system_prompt из конфига ✅

**Проблема:**
```python
# converter/md_converter.py:149-157
system = """You are a Markdown to LaTeX converter..."""  # ХАРДКОД!
# self.system_prompt из __init__ игнорируется
```

**Решение:**
- [ ] Заменить хардкод на `self.system_prompt`
- [ ] Fallback на дефолтный промпт если конфиг пуст
- [ ] Добавить валидацию промпта

**Файлы:** converter/md_converter.py:149-157

---

### QW-4: Универсальная очистка LLM ответов ✅

**Проблема:**
```python
# converter/md_converter.py:243-247
response = re.sub(r'```latex\n?', '', response)  # Только latex!
# Не обрабатывает: ```tex, ```LATEX, ```LaTeX, ``` без языка
```

**Решение:**
- [ ] Универсальный regex для любых fences
- [ ] Удалять преамбулу (`\documentclass`, `\begin{document}`)
- [ ] Тесты с разными вариантами ответов

**Файлы:** converter/md_converter.py:234-247

---

### QW-5: Исправить LLM validation suggestions ✅

**Проблема:**
```python
# validator/validate.py:239 промпт:
"suggestions": ["list of fixes"],  # МАССИВ

# validator/validate.py:169 код:
suggestion=validation_result.get('suggestion', '')  # СТРОКА!
```

**Решение:**
- [ ] Изменить промпт на `"suggestion": "single fix"` (единственное число)
- [ ] Или в коде брать `suggestions[0]` если массив
- [ ] Синхронизировать Issue.suggestion с промптом

**Файлы:** validator/validate.py:169, 239

---

### QW-6: Исправить files_checked ✅

**Проблема:**
```python
# validator/validate.py:281
files_checked=len(self.files_order)  # Всегда весь список!
# Даже если валидировали один файл через --file
```

**Решение:**
- [ ] Добавить счетчик `self.files_validated = 0`
- [ ] Инкрементировать в `validate_file()`
- [ ] Использовать в отчете

**Файлы:** validator/validate.py:281, 60-106

---

### QW-7: Добавить retry логику в OllamaClient 🔥

**Проблема:**
```python
# converter/ollama_client.py:60-93
# Только ОДИН try-except, нет повторных попыток!
# TODO_v2.md требует: max_retries=3, exponential backoff
```

**Решение:**
- [ ] Обернуть в `for attempt in range(self.max_retries)`
- [ ] Exponential backoff: `wait_time = 2 ** attempt`
- [ ] Логировать каждую попытку
- [ ] Обработать Timeout, ConnectionError отдельно
- [ ] Обновить статистику (failed_requests)

**Файлы:** converter/ollama_client.py:31-94

**Пример из TODO_v2.md:**
```python
for attempt in range(self.max_retries):
    try:
        response = requests.post(...)
        return result
    except requests.exceptions.Timeout:
        if attempt < self.max_retries - 1:
            wait_time = 2 ** attempt  # 1s, 2s, 4s
            time.sleep(wait_time)
    # ... другие исключения
```

---

### QW-8: Поддержка кириллицы в валидации ✅

**Проблема:**
```python
# validator/rules.py:292
stat_block_pattern = re.compile(r'\*\*[A-Z][^*]+\*\*')  # [A-Z]!
# Не ловит русские имена: **Гоблин**, **Дракон**
```

**Решение:**
- [ ] Заменить `[A-Z]` на `[\p{Lu}]` (Unicode uppercase) или `[A-ZА-ЯЁ]`
- [ ] Использовать библиотеку `regex` вместо `re` для Unicode
- [ ] Тесты с русскими именами

**Файлы:** validator/rules.py:292

---

### QW-9: Улучшить детектор таблиц ✅

**Проблема:**
```python
# validator/validate.py:192, md_converter.py:76
if '|' in line:  # Реагирует на код-блоки!
# Пример: в ```python print("|") ``` тоже детектируется
```

**Решение:**
- [ ] Отслеживать состояние `in_code_block` (ограждения ``` ... ```)
- [ ] Игнорировать строки внутри код-блоков
- [ ] Тесты с таблицами внутри/снаружи код-блоков

**Файлы:** validator/validate.py:178-212, converter/md_converter.py:61-97

---

### ✅ СТАТУС QUICK WINS (2025-10-30)

✅ **ЗАВЕРШЕНО** - все 9 исправлений реализованы:
- ✅ QW-1: Унифицировать артефакты (main.tex → output.tex)
- ✅ QW-2: Файловое логирование (converter/logging_setup.py)
- ✅ QW-3: Использовать system_prompt из конфига
- ✅ QW-4: Универсальная очистка LLM ответов
- ✅ QW-5: Исправить LLM validation suggestions
- ✅ QW-6: Исправить files_checked счетчик
- ✅ QW-7: Добавить retry логику в OllamaClient (exponential backoff)
- ✅ QW-8: Поддержка кириллицы в валидации стат-блоков
- ✅ QW-9: Улучшить детектор таблиц (игнорировать код-блоки)

✅ **Коммит:** `3055d24 - fix: Critical issues from CODE_AUDIT - Quick Wins (QW-1 to QW-9)`

---

## Фаза 0: Инициализация Проекта (ЗАВЕРШЕНА ✅)

**Цель:** Создать профессиональную структуру проекта с правильными настройками

### 0.1 Git Репозиторий и Структура

**Критерии приемки:**
- [ ] Git репозиторий инициализирован с `.gitignore`
- [ ] Структура директорий создана согласно спецификации
- [ ] Initial commit сделан с понятным сообщением

**Артефакты:**
- `.gitignore` (Python, LaTeX, Build artifacts)
- Структура директорий:
  ```
  ttrpg-tex/
  ├── converter/          # Модули конвертации
  ├── validator/          # Модули валидации
  ├── templates/          # LaTeX шаблоны
  ├── input_md/          # Входные файлы
  ├── build/             # Артефакты (в .gitignore)
  ├── tests/             # Тесты
  ├── docs/              # Документация
  └── scripts/           # Утилиты
  ```

**Команды:**
```bash
git init
git branch -M master
# Создать .gitignore
git add .
git commit -m "chore: initialize project structure"
```

**DoD проверка:**
- ✅ Все директории созданы
- ✅ `.gitignore` работает (build/ не отслеживается)
- ✅ Коммит в истории

---

### 0.2 Конфигурация Проекта

**Критерии приемки:**
- [ ] `pyproject.toml` создан с зависимостями
- [ ] `.env.example` с полной документацией параметров
- [ ] `.editorconfig` для унификации стилей
- [ ] Виртуальное окружение работает

**Артефакты:**
- `pyproject.toml`:
  ```toml
  [project]
  name = "ttrpg-latex-builder"
  version = "0.1.0"
  requires-python = ">=3.8"
  dependencies = [
      "PyYAML>=6.0",
      "requests>=2.31.0",
      "mistune>=3.0.0",
      "Jinja2>=3.1.2",
  ]

  [project.optional-dependencies]
  dev = ["pytest>=7.0", "black>=22.0", "flake8>=4.0", "mypy>=0.950"]
  ```

- `.env.example` (YAML формат):
  ```yaml
  # Ollama API Configuration
  api:
    url: http://172.20.180.215:11434/v1  # Ollama API endpoint
    model: gemma3:27b                     # Model name
    temperature: 0.2                      # 0.0-1.0, lower = more deterministic
    max_input_tokens: 4096                # Max tokens per chunk
    response_timeout_seconds: 120         # Request timeout

  # Validation Settings
  validation:
    enabled: true
    check_headers_hierarchy: true
    check_tables_structure: true
    check_hex_codes: true
    llm_validate_tables: false            # LLM-assisted validation (slower)

  # LaTeX Compilation
  latex:
    compiler: xelatex
    use_docker: true
    docker_image: ttrpg-latex:latest
    template: templates/base.tex

  # Paths
  paths:
    build: build/
    output_pdf: build/output.pdf
    logs: build/logs/
  ```

- `.editorconfig`:
  ```ini
  root = true

  [*]
  charset = utf-8
  end_of_line = lf
  insert_final_newline = true
  trim_trailing_whitespace = true

  [*.py]
  indent_style = space
  indent_size = 4

  [*.{yaml,yml}]
  indent_style = space
  indent_size = 2
  ```

**Команды:**
```bash
uv venv
source .venv/bin/activate
uv pip install .
```

**DoD проверка:**
- ✅ `uv pip install .` работает без ошибок
- ✅ `.env.example` документирует все параметры
- ✅ Virtual environment активируется

---

### 0.3 Makefile для Автоматизации

**Критерии приемки:**
- [ ] Команды для всех основных операций
- [ ] `make help` показывает все команды с описаниями
- [ ] Цветной вывод для лучшей читаемости

**Артефакты:**
- `Makefile` с командами:
  - `help` - показать все команды
  - `install` - установить зависимости
  - `docker-build` - собрать Docker образ
  - `validate` - валидировать все файлы
  - `validate-file FILE=...` - валидировать один файл
  - `build` - собрать PDF
  - `build-single FILE=...` - собрать один файл
  - `clean` - очистить артефакты
  - `test` - запустить тесты
  - `logs` - показать последние логи

**Пример Makefile:**
```makefile
.PHONY: help install validate build clean test

CYAN = \033[0;36m
GREEN = \033[0;32m
NC = \033[0m

help: ## Show this help
	@echo "$(CYAN)Available commands:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

install: ## Install dependencies
	uv pip install .

validate: ## Validate all MD files
	python3 validate.py

build: ## Build complete PDF
	python3 build.py

clean: ## Clean build artifacts
	rm -rf build/output.* build/*.aux build/*.log
```

**DoD проверка:**
- ✅ `make help` работает и показывает все команды
- ✅ `make install` устанавливает зависимости
- ✅ Команды работают на Linux/Mac

---

### 0.4 Базовая Документация

**Критерии приемки:**
- [ ] `README.md` с кратким описанием и quick start
- [ ] `CLAUDE.md` с контекстом для Claude Code
- [ ] `CONTRIBUTING.md` с процессом разработки

**Артефакты:**
- `README.md` - описание проекта, требования, быстрый старт
- `CLAUDE.md` - структура проекта, ключевые концепции, общие задачи
- `CONTRIBUTING.md` - как настроить окружение, стиль кода, процесс PR

**DoD проверка:**
- ✅ README понятен новому пользователю
- ✅ CLAUDE.md помогает Claude Code
- ✅ CONTRIBUTING.md описывает процесс разработки

**Метрики успеха Фазы 0:**
- ✅ Проект инициализирован с профессиональной структурой
- ✅ Все инструменты настроены и работают
- ✅ Документация создана
- ✅ Коммит: `"chore: initialize project with professional structure"`

---

## Фаза 1: Ollama Client + Configuration (2-3 дня)

**Цель:** Надежное взаимодействие с LLM и удобная загрузка конфигурации

### 1.1 Загрузчик Конфигурации

**Файл:** `converter/config_loader.py`

**Критерии приемки:**
- [ ] Читает YAML из `.env` файла
- [ ] Валидирует обязательные поля (api.url, api.model)
- [ ] Поддерживает переменные окружения (override)
- [ ] Поддерживает dot notation для доступа (`config.get('api.url')`)
- [ ] Возвращает typed структуру (dataclass или TypedDict)

**Артефакты:**
```python
# converter/config_loader.py
from pathlib import Path
from typing import Dict, Any, Optional
import yaml
import os

class ConfigLoader:
    """Load and validate configuration from YAML .env file."""

    def __init__(self, config_path: str = '.env'):
        self.config_path = Path(config_path)
        self._config: Optional[Dict[str, Any]] = None

    def load(self) -> Dict[str, Any]:
        """Load configuration from file.

        Returns:
            Configuration dictionary

        Raises:
            FileNotFoundError: If config file not found
            ValueError: If required fields missing
        """
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)

        # Override with environment variables
        self._apply_env_overrides()

        # Validate required fields
        self._validate()

        return self._config

    def get(self, key: str, default: Any = None) -> Any:
        """Get config value using dot notation.

        Args:
            key: Key in dot notation (e.g., 'api.url')
            default: Default value if key not found

        Returns:
            Config value or default
        """
        if self._config is None:
            self.load()

        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides."""
        # OLLAMA_URL -> api.url
        if url := os.getenv('OLLAMA_URL'):
            self._config['api']['url'] = url

        # OLLAMA_MODEL -> api.model
        if model := os.getenv('OLLAMA_MODEL'):
            self._config['api']['model'] = model

        # OLLAMA_TIMEOUT -> api.response_timeout_seconds
        if timeout := os.getenv('OLLAMA_TIMEOUT'):
            self._config['api']['response_timeout_seconds'] = int(timeout)

    def _validate(self) -> None:
        """Validate required configuration fields."""
        required_fields = [
            ('api', 'url'),
            ('api', 'model'),
        ]

        for *path, field in required_fields:
            value = self._config
            for key in path:
                if key not in value:
                    raise ValueError(f"Missing required config: {'.'.join(path + [field])}")
                value = value[key]

            if field not in value:
                raise ValueError(f"Missing required config: {'.'.join(path + [field])}")
```

**Тесты:**
```python
# tests/unit/test_config_loader.py
import pytest
from converter.config_loader import ConfigLoader

def test_load_valid_config(tmp_path):
    """Test loading valid configuration."""
    config_file = tmp_path / ".env"
    config_file.write_text("""
api:
  url: http://localhost:11434/v1
  model: gemma3:27b
  temperature: 0.2
""")

    loader = ConfigLoader(str(config_file))
    config = loader.load()

    assert config['api']['url'] == 'http://localhost:11434/v1'
    assert config['api']['model'] == 'gemma3:27b'

def test_dot_notation_access(tmp_path):
    """Test dot notation access."""
    config_file = tmp_path / ".env"
    config_file.write_text("""
api:
  url: http://localhost:11434/v1
""")

    loader = ConfigLoader(str(config_file))
    loader.load()

    assert loader.get('api.url') == 'http://localhost:11434/v1'
    assert loader.get('api.missing', 'default') == 'default'

def test_env_override(tmp_path, monkeypatch):
    """Test environment variable override."""
    config_file = tmp_path / ".env"
    config_file.write_text("""
api:
  url: http://localhost:11434/v1
  model: gemma3:27b
""")

    monkeypatch.setenv('OLLAMA_URL', 'http://override:11434/v1')

    loader = ConfigLoader(str(config_file))
    config = loader.load()

    assert config['api']['url'] == 'http://override:11434/v1'

def test_missing_required_field(tmp_path):
    """Test validation of required fields."""
    config_file = tmp_path / ".env"
    config_file.write_text("""
api:
  url: http://localhost:11434/v1
  # model missing
""")

    loader = ConfigLoader(str(config_file))

    with pytest.raises(ValueError, match="Missing required config: api.model"):
        loader.load()
```

**DoD проверка:**
- ✅ Код реализован с type hints и docstrings
- ✅ Unit тесты покрывают все сценарии
- ✅ Документация в docstrings
- ✅ Работает с `.env.example`

---

### 1.2 Ollama API Client

**Файл:** `converter/ollama_client.py`

**Критерии приемки:**
- [ ] Отправка запросов к Ollama API (OpenAI-compatible)
- [ ] Retry логика с exponential backoff (3 попытки)
- [ ] Health check для проверки доступности
- [ ] Подсчет статистики (requests, tokens)
- [ ] Timeout обработка
- [ ] Информативные ошибки

**Артефакты:**
```python
# converter/ollama_client.py
import requests
import logging
import time
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class OllamaClient:
    """Client for Ollama API with retry logic and statistics."""

    def __init__(
        self,
        url: str,
        model: str,
        temperature: float = 0.2,
        timeout: int = 120,
        max_retries: int = 3
    ):
        """Initialize Ollama client.

        Args:
            url: Ollama API endpoint (OpenAI-compatible)
            model: Model name (e.g., gemma3:27b)
            temperature: Temperature for generation (0.0-1.0)
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
        """
        self.url = url.rstrip('/')
        self.model = model
        self.temperature = temperature
        self.timeout = timeout
        self.max_retries = max_retries

        # Statistics
        self.request_count = 0
        self.total_tokens = 0
        self.failed_requests = 0

    def generate(self, prompt: str, system: Optional[str] = None) -> Dict[str, Any]:
        """Generate response from Ollama with retry logic.

        Args:
            prompt: User prompt
            system: Optional system prompt

        Returns:
            Response dictionary with 'response', 'tokens', 'timestamp'

        Raises:
            requests.RequestException: If all retries fail
            ValueError: If response is malformed
        """
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "stream": False,
        }

        last_exception = None

        for attempt in range(self.max_retries):
            try:
                logger.info(f"Calling Ollama API (attempt {attempt + 1}/{self.max_retries})")

                response = requests.post(
                    f"{self.url}/chat/completions",
                    json=payload,
                    timeout=self.timeout
                )
                response.raise_for_status()

                result = response.json()

                # Update statistics
                self.request_count += 1
                tokens = result.get('usage', {}).get('total_tokens', 0)
                self.total_tokens += tokens

                logger.info(f"✓ API call successful (tokens: {tokens})")

                return {
                    "response": result['choices'][0]['message']['content'],
                    "model": self.model,
                    "tokens": tokens,
                    "timestamp": datetime.now().isoformat()
                }

            except requests.exceptions.Timeout as e:
                last_exception = e
                logger.warning(f"Request timeout (attempt {attempt + 1})")
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                    logger.info(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)

            except requests.exceptions.ConnectionError as e:
                last_exception = e
                logger.error(f"Connection error: {e}")
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)

            except requests.exceptions.RequestException as e:
                last_exception = e
                logger.error(f"Request failed: {e}")
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)

            except (KeyError, ValueError) as e:
                last_exception = e
                logger.error(f"Malformed response: {e}")
                raise ValueError(f"Invalid API response: {e}")

        # All retries failed
        self.failed_requests += 1
        logger.error(f"All {self.max_retries} attempts failed")
        raise last_exception

    def health_check(self) -> bool:
        """Check if Ollama API is reachable.

        Returns:
            True if API is healthy, False otherwise
        """
        try:
            # Try to access /api/tags endpoint
            response = requests.get(
                f"{self.url.rsplit('/', 1)[0]}/api/tags",
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"Health check failed: {e}")
            return False

    def get_stats(self) -> Dict[str, Any]:
        """Get API usage statistics.

        Returns:
            Dictionary with requests, tokens, failed requests
        """
        return {
            "requests": self.request_count,
            "total_tokens": self.total_tokens,
            "failed_requests": self.failed_requests,
            "avg_tokens_per_request": (
                self.total_tokens // self.request_count
                if self.request_count > 0
                else 0
            )
        }
```

**Тесты:**
```python
# tests/unit/test_ollama_client.py
import pytest
from unittest.mock import Mock, patch
from converter.ollama_client import OllamaClient

@pytest.fixture
def mock_response():
    """Mock successful API response."""
    response = Mock()
    response.status_code = 200
    response.json.return_value = {
        'choices': [{'message': {'content': 'Test response'}}],
        'usage': {'total_tokens': 100}
    }
    return response

def test_generate_success(mock_response):
    """Test successful generation."""
    with patch('requests.post', return_value=mock_response):
        client = OllamaClient(
            url='http://localhost:11434/v1',
            model='test-model'
        )

        result = client.generate('Test prompt')

        assert result['response'] == 'Test response'
        assert result['tokens'] == 100
        assert client.request_count == 1

def test_generate_with_system_prompt(mock_response):
    """Test generation with system prompt."""
    with patch('requests.post', return_value=mock_response) as mock_post:
        client = OllamaClient(
            url='http://localhost:11434/v1',
            model='test-model'
        )

        client.generate('User prompt', system='System prompt')

        # Check that system message was included
        call_args = mock_post.call_args
        messages = call_args[1]['json']['messages']
        assert len(messages) == 2
        assert messages[0]['role'] == 'system'
        assert messages[1]['role'] == 'user'

def test_generate_retry_on_timeout():
    """Test retry logic on timeout."""
    with patch('requests.post', side_effect=requests.exceptions.Timeout):
        with patch('time.sleep'):  # Mock sleep to speed up test
            client = OllamaClient(
                url='http://localhost:11434/v1',
                model='test-model',
                max_retries=3
            )

            with pytest.raises(requests.exceptions.Timeout):
                client.generate('Test prompt')

            assert client.failed_requests == 1

def test_generate_success_after_retry(mock_response):
    """Test successful generation after retry."""
    with patch('requests.post', side_effect=[
        requests.exceptions.Timeout,
        mock_response
    ]):
        with patch('time.sleep'):
            client = OllamaClient(
                url='http://localhost:11434/v1',
                model='test-model',
                max_retries=3
            )

            result = client.generate('Test prompt')

            assert result['response'] == 'Test response'
            assert client.request_count == 1
            assert client.failed_requests == 0

def test_health_check_success():
    """Test successful health check."""
    mock_response = Mock()
    mock_response.status_code = 200

    with patch('requests.get', return_value=mock_response):
        client = OllamaClient(
            url='http://localhost:11434/v1',
            model='test-model'
        )

        assert client.health_check() is True

def test_health_check_failure():
    """Test failed health check."""
    with patch('requests.get', side_effect=requests.exceptions.ConnectionError):
        client = OllamaClient(
            url='http://localhost:11434/v1',
            model='test-model'
        )

        assert client.health_check() is False

def test_get_stats():
    """Test statistics tracking."""
    with patch('requests.post', return_value=mock_response):
        client = OllamaClient(
            url='http://localhost:11434/v1',
            model='test-model'
        )

        client.generate('Test 1')
        client.generate('Test 2')

        stats = client.get_stats()

        assert stats['requests'] == 2
        assert stats['total_tokens'] == 200
        assert stats['avg_tokens_per_request'] == 100
```

**DoD проверка:**
- ✅ Код реализован с retry логикой
- ✅ Unit тесты покрывают все сценарии (success, timeout, retry)
- ✅ Docstrings с type hints
- ✅ Логирование настроено
- ✅ Статистика работает

**Метрики успеха Фазы 1:**
- ✅ ConfigLoader загружает конфигурацию из YAML
- ✅ OllamaClient успешно делает запросы с retry
- ✅ Health check работает
- ✅ Unit тесты покрытие >80%
- ✅ Коммит: `"feat: add config loader and ollama client with retry logic"`

---

## Фаза 2: Валидация Markdown (3-4 дня)

**Цель:** Гарантировать корректность входных данных до конвертации

### 2.1 Правила Валидации - Структура

**Файл:** `validator/rules.py`

**Критерии приемки:**
- [ ] Dataclass `Issue` с полями: severity, rule, message, location, suggestion
- [ ] Enum `IssueSeverity` (ERROR, WARNING, INFO)
- [ ] Правило: проверка иерархии заголовков (нет пропусков уровней)
- [ ] Правило: проверка структуры таблиц (separator line, одинаковое кол-во колонок)
- [ ] Правило: проверка hex-кодов (4 цифры, нет дубликатов)
- [ ] Каждое правило возвращает `List[Issue]`

**Артефакты:**
```python
# validator/rules.py
from dataclasses import dataclass, asdict
from enum import Enum
from typing import List, Dict, Any
import re

class IssueSeverity(Enum):
    """Severity levels for validation issues."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"

@dataclass
class Issue:
    """Validation issue."""
    severity: IssueSeverity
    rule: str
    message: str
    location: Dict[str, Any]  # {file, line, context}
    suggestion: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "severity": self.severity.value,
            "rule": self.rule,
            "message": self.message,
            "location": self.location,
            "suggestion": self.suggestion
        }

    def __str__(self) -> str:
        """Human-readable representation."""
        icon = {"error": "❌", "warning": "⚠️", "info": "ℹ️"}[self.severity.value]
        location = f"{self.location['file']}:{self.location.get('line', '?')}"
        return f"{icon} [{self.rule}] {location} - {self.message}"

class ValidationRules:
    """Collection of validation rules for Markdown."""

    @staticmethod
    def check_header_hierarchy(content: str, filename: str) -> List[Issue]:
        """Check that header levels don't skip (e.g., h1 -> h3 without h2).

        Args:
            content: Markdown content
            filename: Source filename for error reporting

        Returns:
            List of issues found
        """
        issues = []
        lines = content.split('\n')
        last_level = 0

        for line_num, line in enumerate(lines, 1):
            # Match headers: # Header, ## Header, etc.
            match = re.match(r'^(#{1,6})\s+(.+)$', line)
            if not match:
                continue

            level = len(match.group(1))
            title = match.group(2)

            # Check if we skipped a level
            if level > last_level + 1:
                issues.append(Issue(
                    severity=IssueSeverity.WARNING,
                    rule="header_hierarchy",
                    message=f"Header level skipped: h{last_level} -> h{level} ('{title}')",
                    location={
                        "file": filename,
                        "line": line_num,
                        "context": line[:80]
                    },
                    suggestion=f"Add h{last_level + 1} header before this h{level}"
                ))

            last_level = level

        return issues

    @staticmethod
    def check_table_structure(content: str, filename: str) -> List[Issue]:
        """Check markdown table structure (separator line, column count).

        Args:
            content: Markdown content
            filename: Source filename

        Returns:
            List of issues found
        """
        issues = []
        lines = content.split('\n')
        in_table = False
        table_start = 0
        table_lines = []

        for line_num, line in enumerate(lines, 1):
            if '|' in line:
                if not in_table:
                    in_table = True
                    table_start = line_num
                    table_lines = [line]
                else:
                    table_lines.append(line)
            else:
                if in_table and table_lines:
                    # End of table - validate it
                    issues.extend(
                        ValidationRules._validate_table(
                            table_lines, table_start, filename
                        )
                    )
                    in_table = False
                    table_lines = []

        # Handle last table
        if in_table and table_lines:
            issues.extend(
                ValidationRules._validate_table(
                    table_lines, table_start, filename
                )
            )

        return issues

    @staticmethod
    def _validate_table(
        table_lines: List[str],
        start_line: int,
        filename: str
    ) -> List[Issue]:
        """Validate a single table."""
        issues = []

        if len(table_lines) < 2:
            return issues

        # Check for separator line (should be second line)
        has_separator = False
        separator_idx = -1

        for i in range(min(3, len(table_lines))):
            # Separator line contains only: |, -, :, space
            if all(c in '|-: \t' for c in table_lines[i]):
                has_separator = True
                separator_idx = i
                break

        if not has_separator:
            issues.append(Issue(
                severity=IssueSeverity.WARNING,
                rule="table_separator",
                message="Table missing separator line (with dashes)",
                location={
                    "file": filename,
                    "line": start_line,
                    "context": table_lines[0][:80]
                },
                suggestion="Add separator line: | --- | --- | (after header)"
            ))

        # Check column count consistency
        col_counts = [line.count('|') for line in table_lines]
        if len(set(col_counts)) > 1:
            issues.append(Issue(
                severity=IssueSeverity.ERROR,
                rule="table_columns",
                message=f"Inconsistent column count in table: {set(col_counts)}",
                location={
                    "file": filename,
                    "line": start_line,
                    "context": f"{len(table_lines)} rows"
                },
                suggestion="Ensure all rows have same number of | pipes"
            ))

        return issues

    @staticmethod
    def check_hex_codes(content: str, filename: str) -> List[Issue]:
        """Check hex grid codes (4-digit format like 0211, 1213).

        Args:
            content: Markdown content
            filename: Source filename

        Returns:
            List of issues found
        """
        issues = []
        lines = content.split('\n')
        seen_codes = {}

        for line_num, line in enumerate(lines, 1):
            # Find 4-digit hex codes (e.g., 0211)
            for match in re.finditer(r'\b(\d{4})\b', line):
                code = match.group(1)

                # Check for duplicates
                if code in seen_codes:
                    issues.append(Issue(
                        severity=IssueSeverity.WARNING,
                        rule="hex_duplicate",
                        message=f"Duplicate hex code: {code} (also at line {seen_codes[code]})",
                        location={
                            "file": filename,
                            "line": line_num,
                            "context": line[:80]
                        },
                        suggestion="Each hex code should appear only once"
                    ))
                else:
                    seen_codes[code] = line_num

        return issues

    @staticmethod
    def check_dice_notation(content: str, filename: str) -> List[Issue]:
        """Check dice notation (NdM, NdM+K format).

        Args:
            content: Markdown content
            filename: Source filename

        Returns:
            List of issues found
        """
        issues = []
        lines = content.split('\n')

        # Valid dice: d4, d6, d8, d10, d12, d20, d100
        valid_dice = {4, 6, 8, 10, 12, 20, 100}

        for line_num, line in enumerate(lines, 1):
            # Find dice notation: 1d6, 2d8+3, etc.
            for match in re.finditer(r'\b(\d+)d(\d+)([+-]\d+)?\b', line, re.IGNORECASE):
                count = int(match.group(1))
                die = int(match.group(2))
                modifier = match.group(3)

                # Check for suspicious dice
                if die not in valid_dice:
                    issues.append(Issue(
                        severity=IssueSeverity.WARNING,
                        rule="dice_notation",
                        message=f"Unusual die type: d{die} (expected d4/d6/d8/d10/d12/d20/d100)",
                        location={
                            "file": filename,
                            "line": line_num,
                            "context": match.group(0)
                        },
                        suggestion=f"Check if d{die} is correct"
                    ))

                # Check for suspicious counts
                if count == 0:
                    issues.append(Issue(
                        severity=IssueSeverity.WARNING,
                        rule="dice_notation",
                        message=f"Zero dice count: {match.group(0)}",
                        location={
                            "file": filename,
                            "line": line_num,
                            "context": match.group(0)
                        },
                        suggestion="Dice count should be at least 1"
                    ))

        return issues

    @staticmethod
    def check_stat_block_completeness(content: str, filename: str) -> List[Issue]:
        """Check TTRPG stat blocks for required fields.

        Args:
            content: Markdown content
            filename: Source filename

        Returns:
            List of issues found
        """
        issues = []
        lines = content.split('\n')

        # Required fields in stat block
        required_fields = ['Class:', 'Level:', 'HP:', 'AC:']

        in_stat_block = False
        stat_block_start = 0
        found_fields = set()

        for line_num, line in enumerate(lines, 1):
            # Detect stat block start (heuristic: multiple fields in succession)
            if any(field in line for field in required_fields):
                if not in_stat_block:
                    in_stat_block = True
                    stat_block_start = line_num
                    found_fields = set()

                # Track found fields
                for field in required_fields:
                    if field in line:
                        found_fields.add(field)

            # Detect stat block end (empty line or new section)
            elif in_stat_block and (not line.strip() or line.startswith('#')):
                # Check if all required fields were found
                missing_fields = set(required_fields) - found_fields

                if missing_fields:
                    issues.append(Issue(
                        severity=IssueSeverity.WARNING,
                        rule="stat_block",
                        message=f"Stat block missing fields: {', '.join(sorted(missing_fields))}",
                        location={
                            "file": filename,
                            "line": stat_block_start,
                            "context": f"Stat block at line {stat_block_start}"
                        },
                        suggestion=f"Add missing fields to stat block"
                    ))

                in_stat_block = False
                found_fields = set()

        return issues
```

**Тесты:**
```python
# tests/unit/test_validation_rules.py
import pytest
from validator.rules import ValidationRules, IssueSeverity

def test_check_header_hierarchy_valid():
    """Test valid header hierarchy."""
    content = """
# Chapter 1
## Section 1.1
### Subsection 1.1.1
## Section 1.2
"""
    issues = ValidationRules.check_header_hierarchy(content, "test.md")
    assert len(issues) == 0

def test_check_header_hierarchy_skip():
    """Test skipped header level."""
    content = """
# Chapter 1
### Subsection (skipped h2)
"""
    issues = ValidationRules.check_header_hierarchy(content, "test.md")
    assert len(issues) == 1
    assert issues[0].rule == "header_hierarchy"
    assert issues[0].severity == IssueSeverity.WARNING

def test_check_table_structure_valid():
    """Test valid table structure."""
    content = """
| Column 1 | Column 2 |
| -------- | -------- |
| Value 1  | Value 2  |
"""
    issues = ValidationRules.check_table_structure(content, "test.md")
    assert len(issues) == 0

def test_check_table_structure_no_separator():
    """Test table without separator."""
    content = """
| Column 1 | Column 2 |
| Value 1  | Value 2  |
"""
    issues = ValidationRules.check_table_structure(content, "test.md")
    assert len(issues) == 1
    assert issues[0].rule == "table_separator"

def test_check_table_structure_inconsistent_columns():
    """Test table with inconsistent columns."""
    content = """
| Column 1 | Column 2 |
| -------- | -------- |
| Value 1  | Value 2  |
| Value 3  |
"""
    issues = ValidationRules.check_table_structure(content, "test.md")
    assert any(issue.rule == "table_columns" for issue in issues)
    assert any(issue.severity == IssueSeverity.ERROR for issue in issues)

def test_check_hex_codes_no_duplicates():
    """Test hex codes without duplicates."""
    content = """
Location 0211 has a village.
Location 1213 has a dungeon.
"""
    issues = ValidationRules.check_hex_codes(content, "test.md")
    assert len(issues) == 0

def test_check_hex_codes_duplicates():
    """Test duplicate hex codes."""
    content = """
Location 0211 has a village.
Another description of 0211.
"""
    issues = ValidationRules.check_hex_codes(content, "test.md")
    assert len(issues) == 1
    assert issues[0].rule == "hex_duplicate"

def test_check_dice_notation_valid():
    """Test valid dice notation."""
    content = """
The goblin deals 1d6 damage.
The dragon deals 3d8+5 damage.
"""
    issues = ValidationRules.check_dice_notation(content, "test.md")
    assert len(issues) == 0

def test_check_dice_notation_invalid():
    """Test invalid dice notation."""
    content = """
The creature deals 1d7 damage.
Another deals 0d6 damage.
"""
    issues = ValidationRules.check_dice_notation(content, "test.md")
    assert len(issues) >= 2
    assert all(issue.rule == "dice_notation" for issue in issues)

def test_check_stat_block_complete():
    """Test complete stat block."""
    content = """
**Goblin**
Class: Warrior
Level: 1
HP: 10
AC: 14
"""
    issues = ValidationRules.check_stat_block_completeness(content, "test.md")
    assert len(issues) == 0

def test_check_stat_block_incomplete():
    """Test incomplete stat block."""
    content = """
**Goblin**
Class: Warrior
Level: 1
"""
    issues = ValidationRules.check_stat_block_completeness(content, "test.md")
    assert len(issues) == 1
    assert issues[0].rule == "stat_block"
    assert "HP:" in issues[0].message or "AC:" in issues[0].message
```

**DoD проверка:**
- ✅ Все правила реализованы
- ✅ Unit тесты для каждого правила
- ✅ Docstrings с примерами
- ✅ Issue dataclass с to_dict() и __str__()

---

### 2.2 Основной Валидатор

**Файл:** `validator/validate.py`

**Критерии приемки:**
- [ ] Класс `MDValidator` с методами validate_file(), validate_all_files()
- [ ] Dataclass `ValidationReport` с метриками
- [ ] Метод save_report() сохраняет JSON отчет
- [ ] Метод print_summary() выводит краткий отчет
- [ ] Интеграция всех правил валидации

**Артефакты:**
```python
# validator/validate.py
import json
import logging
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime

from validator.rules import ValidationRules, Issue, IssueSeverity

logger = logging.getLogger(__name__)

@dataclass
class ValidationReport:
    """Validation report summary."""
    timestamp: str
    files_checked: int
    total_issues: int
    errors: int
    warnings: int
    infos: int
    issues: List[Dict[str, Any]]

class MDValidator:
    """Markdown validator for TTRPG content."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize validator.

        Args:
            config: Configuration dictionary with validation settings
        """
        self.config = config
        self.validation_config = config.get('validation', {})
        self.files_order = config.get('files', [])
        self.issues: List[Issue] = []

    def validate_file(self, filepath: str) -> List[Issue]:
        """Validate single markdown file.

        Args:
            filepath: Path to markdown file

        Returns:
            List of issues found
        """
        path = Path(filepath)
        if not path.exists():
            logger.error(f"File not found: {filepath}")
            return []

        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        logger.info(f"Validating: {filepath}")
        file_issues = []

        # Run all enabled rules
        if self.validation_config.get('check_headers_hierarchy', True):
            file_issues.extend(
                ValidationRules.check_header_hierarchy(content, filepath)
            )

        if self.validation_config.get('check_tables_structure', True):
            file_issues.extend(
                ValidationRules.check_table_structure(content, filepath)
            )

        if self.validation_config.get('check_hex_codes', True):
            file_issues.extend(
                ValidationRules.check_hex_codes(content, filepath)
            )

        if self.validation_config.get('check_dice_notation', True):
            file_issues.extend(
                ValidationRules.check_dice_notation(content, filepath)
            )

        if self.validation_config.get('check_stat_blocks', True):
            file_issues.extend(
                ValidationRules.check_stat_block_completeness(content, filepath)
            )

        self.issues.extend(file_issues)
        logger.info(f"Found {len(file_issues)} issues in {filepath}")

        return file_issues

    def validate_all_files(self) -> List[Issue]:
        """Validate all files in configured order.

        Returns:
            List of all issues found
        """
        for filepath in self.files_order:
            self.validate_file(filepath)

        return self.issues

    def get_report(self) -> ValidationReport:
        """Generate validation report.

        Returns:
            ValidationReport with metrics
        """
        error_count = sum(
            1 for issue in self.issues
            if issue.severity == IssueSeverity.ERROR
        )
        warning_count = sum(
            1 for issue in self.issues
            if issue.severity == IssueSeverity.WARNING
        )
        info_count = sum(
            1 for issue in self.issues
            if issue.severity == IssueSeverity.INFO
        )

        return ValidationReport(
            timestamp=datetime.now().isoformat(),
            files_checked=len(self.files_order),
            total_issues=len(self.issues),
            errors=error_count,
            warnings=warning_count,
            infos=info_count,
            issues=[issue.to_dict() for issue in self.issues]
        )

    def save_report(self, filepath: str):
        """Save validation report to JSON file.

        Args:
            filepath: Output file path
        """
        report = self.get_report()

        # Ensure directory exists
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(asdict(report), f, ensure_ascii=False, indent=2)

        logger.info(f"Report saved to: {filepath}")

    def print_summary(self):
        """Print validation summary to console."""
        report = self.get_report()

        print("\n" + "=" * 70)
        print(f"VALIDATION REPORT - {report.timestamp}")
        print("=" * 70)
        print(f"Files checked: {report.files_checked}")
        print(f"Total issues: {report.total_issues}")
        print(f"  ❌ Errors:   {report.errors}")
        print(f"  ⚠️  Warnings: {report.warnings}")
        print(f"  ℹ️  Info:     {report.infos}")

        if self.issues:
            print("\nDetailed Issues:")
            print("-" * 70)
            for issue in self.issues[:20]:  # Show first 20
                print(f"\n{issue}")

            if len(self.issues) > 20:
                print(f"\n... and {len(self.issues) - 20} more issues")

        print("\n" + "=" * 70)
```

**DoD проверка:**
- ✅ Validator интегрирует все правила
- ✅ Отчеты генерируются в JSON
- ✅ Console output информативен
- ✅ Docstrings с type hints

---

### 2.3 CLI Скрипт Валидации

**Файл:** `validate.py`

**Критерии приемки:**
- [ ] Аргументы: --config, --file, --llm, --output
- [ ] Запуск валидации с выводом результатов
- [ ] Сохранение отчета в JSON
- [ ] Exit codes: 0 (ok), 1 (errors), 2 (warnings only)

**Артефакты:**
```python
# validate.py
#!/usr/bin/env python3
"""Markdown validation script for TTRPG content."""

import sys
import logging
import argparse
from pathlib import Path

from converter.config_loader import ConfigLoader
from validator.validate import MDValidator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_argparse():
    """Setup command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Validate TTRPG Markdown files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 validate.py                             # Validate all files
  python3 validate.py --file input_md/file.md    # Validate one file
  python3 validate.py --output report.json       # Custom report path
        """
    )

    parser.add_argument(
        '--config',
        default='.env',
        help='Path to config file (default: .env)'
    )
    parser.add_argument(
        '--file',
        help='Validate single file instead of all'
    )
    parser.add_argument(
        '--output',
        default='build/validation_report.json',
        help='Output report path (default: build/validation_report.json)'
    )
    parser.add_argument(
        '--llm',
        action='store_true',
        help='Enable LLM-assisted validation (slower)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )

    return parser.parse_args()

def main():
    """Main validation script."""
    args = setup_argparse()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Load configuration
    logger.info("Loading configuration...")
    try:
        config_loader = ConfigLoader(args.config)
        config = config_loader.load()
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return 2

    # Override files if single file specified
    if args.file:
        config['files'] = [args.file]

    if not config.get('files'):
        logger.error("No files to validate")
        return 2

    # Enable LLM validation if requested
    if args.llm:
        config['validation']['llm_validate_tables'] = True
        logger.info("LLM-assisted validation enabled")

    # Run validation
    logger.info(f"Validating {len(config['files'])} file(s)...")

    try:
        validator = MDValidator(config)
        validator.validate_all_files()

        # Save report
        validator.save_report(args.output)

        # Print summary
        validator.print_summary()

        # Return appropriate exit code
        report = validator.get_report()

        if report.errors > 0:
            logger.error(f"Validation failed: {report.errors} errors found")
            return 1
        elif report.warnings > 0:
            logger.warning(f"Validation passed with {report.warnings} warnings")
            return 0
        else:
            logger.info("✅ Validation passed with no issues")
            return 0

    except Exception as e:
        logger.error(f"Validation failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 2

if __name__ == '__main__':
    sys.exit(main())
```

**Makefile команды:**
```makefile
validate: ## Validate all markdown files
	python3 validate.py

validate-file: ## Validate single file (FILE=path/to/file.md)
	python3 validate.py --file $(FILE)

validate-llm: ## Validate with LLM assistance
	python3 validate.py --llm
```

**DoD проверка:**
- ✅ CLI работает со всеми опциями
- ✅ Exit codes правильные
- ✅ Отчет сохраняется
- ✅ Makefile команды добавлены
- ✅ README обновлен

**Метрики успеха Фазы 2:**
- ✅ Все правила валидации работают
- ✅ CLI скрипт функционален
- ✅ Отчеты генерируются корректно
- ✅ Unit тесты покрытие >80%
- ✅ Проверка на PointsOfLight-00.md находит issues
- ✅ Коммит: `"feat: add markdown validation with comprehensive rules"`

---

## Фаза 3: Базовая Конвертация MD→LaTeX (3-4 дня)

**Цель:** Получить working MVP конвертации через LLM

*(Продолжение в следующем сообщении из-за ограничения длины...)*

---

## Дорожная Карта (Реалистичные Оценки)

### Спринт 1 (Недели 1-2): Фундамент
- Фаза 0: Инициализация (1-2 дня)
- Фаза 1: Ollama Client + Config (2-3 дня)
- Фаза 2: Валидация (3-4 дня)
- **Цель:** Валидация работает, можем проверять MD файлы

### Спринт 2 (Недели 3-4): MVP Конвертации
- Фаза 3: Базовая Конвертация MD→LaTeX (3-4 дня)
- Фаза 4: Docker + Сборка PDF (2-3 дня)
- **Цель:** MD → PDF pipeline работает end-to-end

### Спринт 3 (Недели 5-6): Качество
- Фаза 5: Гибридная Конвертация (4-5 дней)
- Фаза 6: TTRPG Специфика (3-4 дня)
- **Цель:** Качество PDF профессиональное

### Спринт 4 (Недели 7-8): Production Ready
- Фаза 7: Безопасность (2-3 дня)
- Фаза 8: Оптимизация (3-4 дня)
- Фаза 9: Тесты + CI/CD (4-5 дней)
- **Цель:** Production-ready система

### Финальная Полировка (Неделя 9)
- Документация
- Performance testing
- Bug fixes
- Release preparation

**Итого: 8-9 недель** (более реалистично чем 4 недели)

---

## 📊 Метрики Успеха Проекта

| Метрика | Цель |
|---------|------|
| **Code Coverage** | >70% для критичной логики |
| **Валидация** | Все правила работают |
| **Конвертация** | MD→PDF успешна для всех файлов |
| **Performance** | <5 мин на файл без кэша |
| **Кэш ускорение** | 10x для повторных сборок |
| **CI/CD** | Все проверки автоматизированы |
| **Документация** | README + Contributing + Examples |

---

## 🎯 Приоритизация (если времени мало)

### MUST HAVE (MVP - 4 недели)
1. ✅ Фаза 0-2: Инициализация + Валидация
2. ✅ Фаза 3-4: Базовая конвертация + Docker
3. ✅ Базовые тесты

### SHOULD HAVE (6 недель)
4. ✅ Фаза 5: Гибридная конвертация
5. ✅ Фаза 6: TTRPG специфика
6. ✅ CI/CD базовый

### NICE TO HAVE (9 недель)
7. ✅ Фаза 7-8: Безопасность + Оптимизация
8. ✅ Полное тестовое покрытие
9. ✅ Детальная документация

---

**Последнее обновление:** 2025-10-30
**Статус:** Ready for Development
**Автор:** Claude Code (v2 - Professional Edition)

**Удачи в разработке! 🚀**

> **Помните:** DoD для каждой задачи - это не опция, а обязательное требование качества!
