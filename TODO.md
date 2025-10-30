# TODO: MD→LaTeX→PDF конвертер для TTRPG книг

## ✅ Завершено

## 🚧 В процессе
- [ ] Фаза 0: Валидация MD

## 📋 Запланировано

### Фаза 0: Валидация MD (4-6 часов)
- [ ] Создать структуру валидатора (`validator/`)
- [ ] Базовая валидация без LLM (заголовки, hex-коды, базовая структура таблиц)
- [ ] LLM-assisted валидация (сложные таблицы, stat blocks) с чанкингом
- [ ] Интегрировать с Ollama API (gemma3:27b)
- [ ] Реализовать чанкинг (макс 6000 токенов на запрос)
- [ ] Специфичные проверки для TTRPG:
  - [ ] Валидация stat blocks (полнота полей)
  - [ ] Проверка dice notation (d20, 2d6+3)
  - [ ] Консистентность терминологии
- [ ] Создать отчет валидации с предложениями по автофиксу

### Фаза 1: Docker + базовая конвертация (4-6 часов)
- [ ] Docker setup
  - [ ] Dockerfile с TeXLive + XeLaTeX + TTRPG пакеты
  - [ ] docker-compose.yml для удобства
  - [ ] Проверка сборки
- [ ] Базовый LaTeX шаблон
  - [ ] Поддержка русского языка (XeLaTeX + babel)
  - [ ] TTRPG-специфичные пакеты
  - [ ] Правильная типографика
- [ ] Python конвертер MVP
  - [ ] Чтение MD файлов в правильном порядке
  - [ ] Коррекция уровней заголовков
  - [ ] Ollama API клиент
  - [ ] Компиляция через Docker
- [ ] Тест на одном файле (PointsOfLight-00.md)

### Фаза 2: Гибридная конвертация (6-8 часов)
- [ ] Парсинг MD через mistune
- [ ] Гибридный подход (простые элементы → шаблоны, сложные → Ollama)
- [ ] Система промптов для Ollama
- [ ] Постобработка (экранирование, типографика)

### Фаза 3: Автоматизация и полировка (3-4 часа)
- [ ] build.py - главный скрипт сборки
- [ ] Расширение config.yaml
- [ ] TTRPG-специфичный LaTeX шаблон
- [ ] Обновить CLAUDE.md
- [ ] Финальное тестирование на всех файлах

## Технические детали

### Ollama API
```yaml
provider: ollama
url: http://llm.iaaras.lan:11434/v1
key: ollama
model: gemma3:27b
temperature: 0.2
```

### Файлы для обработки (в порядке)
1. PointsOfLight-00.md - Introduction
2. PointsOfLight-01.md - Wildlands
3. PointsOfLight-02.1.md - Southlands (part 1)
4. PointsOfLight-02.2.md - Southlands (part 2)
5. PointsOfLight-03.1.md - Borderlands (part 1)
6. PointsOfLight-03.2.md - Borderlands (part 2)
7. PointsOfLight-04.md - Acheront Swamp
