# 🚀 ЗАПУСК БОТА

## ✅ Файлы созданы!

- `.env` — ваши данные (токен, ID)
- `.env.example` — шаблон для репозитория
- `.gitignore` — защита от утечки данных

---

## 📋 Быстрый старт (локально)

### 1. Установите зависимости
```bash
cd bot
pip install -r requirements.txt
```

### 2. Запустите бота
```bash
python main.py
```

### 3. Проверьте работу
- Напишите боту в Telegram: `/start`
- Должно появиться меню

---

## ☁️ Запуск на Render (бесплатно)

### 1. Создайте файл `render.yaml` в папке `bot`:
```yaml
services:
  - type: web
    name: tg-bot
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: python main.py
    envVars:
      - key: BOT_TOKEN
        sync: false
      - key: ADMIN_IDS
        sync: false
      - key: DATABASE_PATH
        value: /tmp/bot_database.db
```

### 2. Загрузите на GitHub
```bash
cd c:\Users\besti\Desktop\tg bot\bot
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/ВАШ_USERNAME/ВАШ_REPO.git
git push -u origin main
```

### 3. Подключите на Render
1. https://render.com → Sign in (GitHub)
2. New → Web Service
3. Выберите ваш репозиторий
4. Region: Frankfurt (ближе к РФ)
5. Build: `pip install -r requirements.txt`
6. Start: `python main.py`
7. Добавьте переменные окружения:
   - `BOT_TOKEN` = ваш токен
   - `ADMIN_IDS` = ваш ID
8. Deploy!

---

## 🗄️ Настройка Neon (PostgreSQL)

### 1. Создайте базу на Neon
1. https://neon.tech → Sign Up
2. Project name: `Bot`
3. Postgres version: `17`
4. Region: **eu-central-1 (Frankfurt)** ⭐
5. Create Project

### 2. Скопируйте Connection String
- Project → Connection Details
- Pooled connection
- Копируйте строку

### 3. Обновите `.env`:
```
BOT_TOKEN=ваш_новый_токен
ADMIN_IDS=8470400419
DATABASE_PATH=bot_database.db
DATABASE_URL=postgresql://user:pass@host.neon.tech/dbname?sslmode=require
```

### 4. На Render добавьте переменную:
- `DATABASE_URL` = ваша строка подключения

---

## ⚠️ БЕЗОПАСНОСТЬ

### СРОЧНО смените токен!
Вы опубликовали свой токен в чате!

1. Откройте @BotFather
2. `/revoke`
3. Выберите бота
4. Получите новый токен
5. Обновите `.env` и Render

### Никогда не загружайте `.env` на GitHub!
Файл `.gitignore` уже настроен — `.env` не попадёт в репозиторий.

---

## 🔧 Проверка работы

### Локально:
```bash
python main.py
```

Если видите:
```
2024-03-26 12:00:00 - INFO - Бот запущен...
```

✅ Всё работает!

### На Render:
- Зайдите в Dashboard → Logs
- Должно быть: "Бот запущен..."

---

## 📊 Структура проекта

```
bot/
├── .env              # Ваши данные (НЕ загружать на GitHub!)
├── .env.example      # Шаблон для репозитория
├── .gitignore        # Защита от утечки
├── config.py         # Конфигурация
├── main.py           # Точка входа
├── requirements.txt  # Зависимости
├── render.yaml       # Для Render
├── README.md         # Инструкция
├── LAUNCH.md         # Этот файл
├── models/
│   └── database.py   # База данных (SQLite + PostgreSQL)
├── services/
│   ├── game_service.py      # Логика игры
│   └── player_service.py    # Игроки
├── handlers/
│   ├── commands.py   # Команды
│   ├── game.py       # Игра (кубики)
│   └── menu.py       # Меню
└── keyboards/
    └── inline.py     # Кнопки
```

---

## 🆘 Если что-то не работает

### Ошибка "BOT_TOKEN не найден"
- Проверьте `.env` — должен быть в папке `bot`
- Перезапустите бота

### Ошибка "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### Бот не отвечает
1. Проверьте токен в @BotFather
2. Проверьте логи на Render
3. Убедитесь что бот добавлен в группу

### Данные исчезают после перезапуска
- Используйте PostgreSQL (Neon) вместо SQLite

---

Удачи! 🎮
