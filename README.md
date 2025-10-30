# TTRPG LaTeX Builder

Система для конвертации TTRPG книг из Markdown в PDF через LaTeX с помощью LLM (Ollama).

## 🎯 Возможности

- ✅ Валидация Markdown файлов (структура, таблицы, hex-коды)
- ✅ LLM-assisted конвертация MD → LaTeX через Ollama (gemma3:27b)
- ✅ Полная поддержка русского языка и Unicode
- ✅ Docker-based LaTeX компиляция (без локальной установки TeX Live)
- ✅ Модульная архитектура для расширения

## 📋 Требования

- Python 3.8+
- Docker и Docker Compose
- Ollama сервер с моделью gemma3:27b (172.20.180.215:11434)

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
# Создать виртуальное окружение
uv venv
source .venv/bin/activate  # Linux/Mac
# или
.venv\Scripts\activate     # Windows

# Установить зависимости
uv pip install .
```

### 2. Конфигурация

Отредактировать `.env`:
```yaml
api:
  url: http://172.20.180.215:11434/v1  # URL вашего Ollama сервера
  model: gemma3:27b
  temperature: 0.2
```

### 3. Валидация файлов

```bash
# Валидировать все файлы
python3 validate.py

# Валидировать один файл
python3 validate.py --file input_md/PointsOfLight-00.md

# С LLM-assisted проверкой
python3 validate.py --llm

# Просмотреть отчет
cat build/validation_report.json
```

### 4. Сборка PDF

```bash
# Собрать все файлы
python3 build.py

# Собрать один файл
python3 build.py --file input_md/PointsOfLight-00.md

# Пропустить валидацию
python3 build.py --skip-validation

# Вывести подробные логи
python3 build.py --verbose
```

## 📁 Структура проекта

```
ttrpg-tex/
├── README.md                 # Этот файл
├── CLAUDE.md                 # Гайд для Claude Code
├── TODO.md                   # Трекинг прогресса
├── .gitignore                # Git исключения
├── Makefile                  # Команды для разработки
│
├── .env                      # Конфигурация проекта (YAML формат)
├── .env.example              # Пример конфигурации
├── pyproject.toml            # Зависимости и метаданные проекта
│
├── Dockerfile                # Docker образ для LaTeX
├── docker-compose.yml        # Docker Compose конфиг
│
├── input_md/                 # Входные Markdown файлы
│   ├── PointsOfLight-00.md
│   ├── PointsOfLight-01.md
│   └── ...
│
├── templates/                # LaTeX шаблоны
│   └── base.tex             # Базовый шаблон
│
├── converter/                # Модули конвертации
│   ├── __init__.py
│   ├── config_loader.py     # Загрузка конфигурации
│   ├── ollama_client.py     # Клиент для Ollama API
│   └── md_converter.py      # MD → LaTeX конвертер
│
├── validator/                # Модули валидации
│   ├── __init__.py
│   ├── rules.py             # Правила валидации
│   └── validate.py          # Основной валидатор
│
├── build/                    # Артефакты сборки
│   ├── output.tex           # Сгенерированный LaTeX
│   ├── output.pdf           # Итоговый PDF
│   ├── logs/                # Логи
│   └── validation_report.json # Отчет валидации
│
├── build.py                  # Главный скрипт сборки
└── validate.py               # Скрипт валидации
```

## 🔧 Команды (Makefile)

```bash
# Помощь
make help

# Установка
make install              # Установить зависимости
make docker-build        # Собрать Docker образ

# Валидация
make validate            # Валидировать все файлы
make validate-file       # Валидировать один файл
make validate-llm        # С LLM проверками

# Сборка
make build               # Собрать PDF
make build-single        # Собрать один файл
make clean               # Очистить артефакты

# Разработка
make logs                # Просмотреть последние логи
make test                # Запустить тесты
```

## 📊 Архитектура

### Pipeline конвертации

```
MD Files
   ↓
[Validation] → Report
   ↓
[MD Converter]
   ├─ Split into chunks (4000 chars max)
   ├─ Ollama API calls (gemma3:27b)
   └─ Combine results
   ↓
[LaTeX Cleanup]
   ├─ Remove duplicate preambles
   ├─ Insert into template
   └─ Generate output.tex
   ↓
[Docker XeLaTeX]
   └─ Compile to PDF
   ↓
PDF Output
```

### Компоненты

| Компонент | Функция | Язык |
|-----------|---------|------|
| `config_loader.py` | Загрузка конфигурации из YAML | Python |
| `ollama_client.py` | API клиент для Ollama | Python |
| `md_converter.py` | Конвертация MD → LaTeX | Python |
| `validate.py` | Валидация MD структуры | Python |
| `base.tex` | LaTeX шаблон | LaTeX |
| `Dockerfile` | Docker окружение | Dockerfile |

## 🎨 Поддерживаемые форматы

### Markdown элементы
- Заголовки (h1-h6)
- Параграфы и текст
- Жирный, курсив, подчеркивание
- Списки (ordered, unordered)
- Таблицы
- Горизонтальные линии
- Блок-коды
- Цитаты

### LaTeX генерация
- Структурированный документ (chapters, sections)
- Красивые таблицы (booktabs)
- Поддержка русского языка (babel, fontspec)
- Разные шрифты и стили
- Footnotes и cross-references

## 🐳 Docker

### Собрать образ

```bash
docker build -t ttrpg-latex:latest .
```

### Компилировать отдельный LaTeX файл

```bash
docker run --rm -v $(pwd)/build:/data/build \
  ttrpg-latex:latest xelatex \
  -interaction=nonstopmode \
  -output-directory=/data/build \
  /data/build/output.tex
```

## 📈 Метрики

### Текущий проект (PointsOfLight)

| Параметр | Значение |
|----------|----------|
| MD файлов | 7 |
| Общий размер MD | ~236 KB |
| Валидация issues | 70 |
| Время валидации | ~1 сек |
| Время конвертации (1 файл) | ~3 мин |
| PDF размер (1 файл) | 46 KB |
| Версия LaTeX | XeLaTeX 3.14159265 |

## 🔍 Валидация

Система выявляет:

- ❌ **Ошибки**: Несоответствие колонок в таблицах
- ⚠️ **Предупреждения**:
  - Дубликаты hex-кодов
  - Таблицы без separator line
  - Пропущенные уровни заголовков
  - Подозрительная нотация dice
  - Неполные stat blocks

## 🚦 Статус проекта

| Фаза | Статус | Прогресс |
|------|--------|----------|
| 0: Инициализация | ✅ 100% | Git, структура, Makefile, документация |
| 1: Ollama + Config | ✅ 95% | ConfigLoader, OllamaClient с retry логикой |
| 2: Валидация | ✅ 100% | Все правила работают, поддержка кириллицы |
| 3: Конвертация | ✅ 90% | MD → LaTeX, таблицы, логирование |

**Последние улучшения (Quick Wins):**
- ✅ Retry логика с exponential backoff в OllamaClient
- ✅ Файловое логирование (build/logs/converter.log)
- ✅ Универсальная очистка LLM ответов
- ✅ Поддержка кириллицы в валидации
- ✅ Унифицированные артефакты (output.tex)
- ✅ Конфигурируемый system_prompt

## 📝 Логирование

Логи автоматически сохраняются в `build/logs/converter.log` (RotatingFileHandler, max 10MB)

```bash
# Просмотреть последние логи
make logs

# Или вручную
tail -50 build/logs/converter.log

# Поиск ошибок
grep ERROR build/logs/converter.log

# Статистика
grep "INFO\|ERROR\|WARNING" build/logs/converter.log | wc -l
```

### Логирование настраивается через `.env`:
```yaml
logging:
  level: INFO              # DEBUG для подробных логов
  format: "[%(levelname)s] %(asctime)s - %(name)s - %(message)s"
  file: build/logs/converter.log
```

## 🐛 Troubleshooting

### Проблема: Timeout при подключении к Ollama

**Решение 1**: Система автоматически повторяет запрос 3 раза с exponential backoff (1s, 2s, 4s)

**Решение 2**: Увеличить `response_timeout_seconds` в `.env` если сервер медленный
```yaml
api:
  response_timeout_seconds: 180  # увеличить с 120
```

**Решение 3**: Увеличить `max_retries` (макс 3)
```python
# В build.py: OllamaClient(url, model, ..., max_retries=5)
```

### Проблема: Docker образ не найден

**Решение**: Пересобрать образ
```bash
docker build -t ttrpg-latex:latest .
```

### Проблема: LaTeX ошибки в PDF

**Решение**: Проверить логи и сгенерированный LaTeX
```bash
# Просмотреть логи конвертации
make logs

# Проверить сгенерированный LaTeX
cat build/output.tex

# Проверить ошибки XeLaTeX
tail -100 build/output.log | grep -A5 "^!"
```

### Проблема: Retry логика не работает

**Решение**: Проверить что OllamaClient инициализирован с правильными параметрами:
```python
ollama_client = OllamaClient(
    url=api_config['url'],
    model=api_config['model'],
    timeout=api_config.get('response_timeout_seconds', 120),
    max_retries=3  # убедитесь что есть
)
```

## 📚 Дополнительные ресурсы

- [Ollama Documentation](https://github.com/ollama/ollama)
- [LaTeX Documentation](https://www.latex-project.org/)
- [XeLaTeX Guide](https://tug.org/TUGboat/tb30-1/tb94vieth.pdf)
- [Babel for Russian](https://ctan.org/pkg/babel-russian)

## 👨‍💻 Разработка

### Создать новое правило валидации

1. Добавить функцию в `validator/rules.py`:
```python
@staticmethod
def check_my_rule(content: str, filename: str) -> List[Issue]:
    """Check something specific."""
    issues = []
    # ... your logic ...
    return issues
```

2. Добавить вызов в `validator/validate.py`:
```python
if self.validation_config.get('check_my_rule'):
    file_issues.extend(ValidationRules.check_my_rule(content, filepath))
```

### Создать новый LaTeX шаблон

1. Создать `templates/custom.tex`
2. Обновить `.env`:
```yaml
latex:
  template: templates/custom.tex
```

## 📄 Лицензия

MIT License

## 👤 Автор

Создано с использованием Claude Code и Ollama
