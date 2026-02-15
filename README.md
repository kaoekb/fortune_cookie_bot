# Fortune Cookie Bot

Telegram-бот на `aiogram`, который генерирует короткие предсказания через OpenAI и умеет отправлять "ежедневную печеньку" по расписанию.

## Что умеет

- По кнопке `🥠 Разломить печеньку` генерирует новое предсказание.
- Настройка ежедневной отправки в формате `HH:MM`.
- Отключение ежедневной рассылки.
- Сохранение настроек пользователя в SQLite.
- Восстановление расписания после перезапуска.

## Стек

- Python 3.12
- aiogram 3
- OpenAI Python SDK
- APScheduler
- SQLite
- Docker + Docker Compose

## Переменные окружения

Создайте файл `.env` в корне проекта:

```env
BOT_TOKEN=your_telegram_bot_token
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini
TZ=Europe/Tallinn
DB_PATH=/app/data/bot.db
```

Обязательные переменные:

- `BOT_TOKEN` - токен Telegram-бота от BotFather.
- `OPENAI_API_KEY` - API-ключ OpenAI.

Опциональные:

- `OPENAI_MODEL` - модель OpenAI (по умолчанию `gpt-4o-mini`).
- `TZ` - таймзона по умолчанию (по умолчанию `Europe/Tallinn`).
- `DB_PATH` - путь к SQLite-файлу (по умолчанию `/app/data/bot.db`).

## Локальный запуск (без Docker)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Запуск через Docker Compose

```bash
docker compose up -d --build
docker compose logs -f
```

Остановка:

```bash
docker compose down
```

База данных хранится в volume `fortune_bot_data`, поэтому настройки пользователей сохраняются между рестартами контейнера.

## Как пользоваться ботом

1. Откройте бота в Telegram и отправьте `/start`.
2. Нажмите `🥠 Разломить печеньку`, чтобы получить предсказание.
3. Нажмите `⏰ Ежедневная печенька` и отправьте время в формате `HH:MM`.
4. Чтобы отключить рассылку, нажмите `🛑 Отключить ежедневную`.

## Структура проекта

- `main.py` - обработчики Telegram, FSM, планировщик и запуск приложения.
- `gpt.py` - генерация предсказаний через OpenAI Responses API.
- `db.py` - работа с SQLite и простые миграции схемы.
- `keyboards.py` - inline-клавиатуры.
- `Dockerfile`, `docker-compose.yml` - контейнеризация.

## Примечания

- Время для ежедневной рассылки валидируется регулярным выражением `HH:MM` (24-часовой формат).
- При старте бота расписание восстанавливается из БД.
- Если OpenAI не вернет текст, бот использует безопасный fallback-предсказание.
