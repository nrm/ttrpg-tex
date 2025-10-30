# Contributing to TTRPG LaTeX Builder

Спасибо за интерес к проекту! Этот документ описывает процесс разработки и внесения изменений.

## 📋 Требования

- Python 3.8+
- Docker и Docker Compose
- Git
- Ollama сервер (для тестирования конвертации)

## 🛠️ Установка для разработки

```bash
# Клонировать репозиторий
git clone <repo-url>
cd ttrpg-tex

# Создать виртуальное окружение
uv venv
source .venv/bin/activate  # Linux/Mac

# Установить зависимости
make install

# Собрать Docker образ
make docker-build
```

## 📝 Рабочий процесс

### 1. Создать ветку для функции

```bash
git checkout -b feature/my-feature
# или
git checkout -b fix/my-bug
```

### 2. Написать код

Следовать рекомендациям:
- **PEP 8** для Python
- **max line length**: 120 символов
- **Type hints** где возможно
- **Docstrings** для функций и классов

### 3. Тестировать

```bash
# Проверить валидацию
make validate

# Собрать PDF
make build-single FILE=input_md/PointsOfLight-00.md

# Смотреть логи
make logs
```

### 4. Создать commit

```bash
# Сценарий коммита следует шаблону:
# type: description
#
# Тип может быть:
# - feat: новая функция
# - fix: исправление баги
# - refactor: рефакторинг кода
# - test: добавление тестов
# - docs: обновление документации
# - chore: другие изменения

git add .
git commit -m "feat: add new validation rule for custom elements"
```

### 5. Push и Create Pull Request

```bash
git push origin feature/my-feature
```

## 🏗️ Архитектура изменений

### Добавить новое правило валидации

1. **Добавить функцию в `validator/rules.py`:**

```python
@staticmethod
def check_custom_rule(content: str, filename: str) -> List[Issue]:
    """Check something specific.

    Args:
        content: File content
        filename: Source filename

    Returns:
        List of issues found
    """
    issues = []
    # ... validation logic ...
    return issues
```

2. **Зарегистрировать в `validator/validate.py`:**

```python
def validate_file(self, filepath: str, auto_fix: bool = False) -> List[Issue]:
    # ... existing code ...

    if self.validation_config.get('check_custom_rule'):
        file_issues.extend(ValidationRules.check_custom_rule(content, filepath))

    # ... rest of code ...
```

3. **Добавить в `.env`:**

```yaml
validation:
  # ... existing settings ...
  check_custom_rule: true
```

### Добавить новый LaTeX шаблон

1. **Создать файл `templates/my-template.tex`**
2. **Обновить `.env`:**

```yaml
latex:
  template: templates/my-template.tex
```

### Улучшить конвертацию

Основные точки расширения в `converter/md_converter.py`:

```python
def _convert_content(self, markdown_content: str) -> str:
    """Override conversion logic here"""
    # ...

def _clean_latex_response(response: str) -> str:
    """Add custom cleanup rules"""
    # ...

def _post_process_latex(latex: str) -> str:
    """Add custom post-processing"""
    # ...
```

## 🧪 Тестирование

### Запустить валидацию

```bash
make validate
make validate-llm
make validate-file FILE=input_md/PointsOfLight-01.md
```

### Запустить конвертацию

```bash
# Собрать одиночный файл
make build-single FILE=input_md/PointsOfLight-00.md

# Собрать все файлы
make build
```

### Проверить результаты

```bash
# Посмотреть логи
make logs

# Посмотреть отчет валидации
make validation-report

# Проверить PDF
file build/output.pdf
pdfinfo build/output.pdf
```

## 📚 Документация

### Обновить README

Все значительные изменения должны быть отражены в `README.md`:
- Новые команды в разделе "Commands"
- Новые модули в разделе "Architecture"
- Новые форматы поддержки в разделе "Features"

### Обновить CLAUDE.md

Если изменение влияет на архитектуру, обновить `CLAUDE.md`:
```bash
# CLAUDE.md содержит интерпретацию для Claude Code
# Обновить здесь информацию для будущих сессий
```

## 🐛 Отладка

### Включить логирование

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Посмотреть сгенерированный LaTeX

```bash
cat build/output.tex | less
```

### Проверить API Ollama

```python
from converter.ollama_client import OllamaClient

client = OllamaClient(
    url="http://172.20.180.215:11434/v1",
    model="gemma3:27b"
)

if client.health_check():
    print("✓ API healthy")
else:
    print("✗ API unavailable")
```

## 🔍 Качество кода

### Форматирование

```bash
# Black для форматирования
black converter/ validator/ *.py

# isort для сортировки импортов
isort converter/ validator/ *.py
```

### Проверка типов

```bash
mypy converter/ validator/
```

### Линтинг

```bash
flake8 converter/ validator/ *.py
```

## 📦 Релиз новой версии

1. Обновить версию в `pyproject.toml` и `__init__.py`
2. Обновить CHANGELOG
3. Создать git tag: `git tag v0.2.0`
4. Push: `git push --tags`

## 💡 Рекомендации

### Оптимизация

- Кэширование результатов Ollama где возможно
- Распараллеливание обработки файлов
- Минимизация запросов к API

### Качество

- Добавлять тесты для новой функциональности
- Документировать нетривиальную логику
- Обрабатывать исключения правильно

### Performance

- Профилировать новый код: `cProfile`
- Избегать больших объектов в памяти
- Использовать генераторы для больших данных

## 📞 Связь

- Создавать issues для обсуждения функций
- Использовать discussions для большого дизайна
- PR должны иметь описание и тесты

## 📄 Лицензия

Участвуя в проекте, вы согласны лицензировать свой код под MIT License.

---

**Спасибо за развитие проекта!** 🚀
