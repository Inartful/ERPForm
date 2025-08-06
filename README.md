# 🧠 SmartForm

**SmartForm** — это веб-приложение на Flask, которое принимает заявки, генерирует технические задания (ТЗ) в формате DOCX, улучшает текст с помощью LLM (Google Gemini) и сохраняет данные в Google Sheets.

---

## 🚀 Возможности

- 📝 Поддержка форм с Editor.js
- 🤖 Интеграция с Google Gemini (LLM) для улучшения текста
- 📄 Генерация DOCX-документа на основе формы
- 📤 Загрузка файлов (PDF, изображения, Excel)
- 📊 Отправка данных в Google Sheets
- 🧠 Защита от спама: reCAPTCHA, honeypot, JS-токены, time-check
- 🔒 Ограничение количества запросов (Rate limiting)
- 📜 Подробное логирование запросов и ошибок

---

## 🛠️ Установка и запуск

### 1. Установить зависимости

Создай виртуальное окружение:

```bash
python -m venv venv
source venv/bin/activate  # или venv\Scripts\activate на Windows
```

Установи зависимости:

```bash
pip install -r requirements.txt
```

### 2. Настроить переменные окружения

Скопируй `.env.example`:

```bash
cp .env.example .env  # или просто создай .env вручную
```

Укажи значения переменных в `.env` — **обязательно**

### 3. Запуск

Запусти через Flask:

```bash
python run.py
```

Или через Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app
```

---

## 📁 Структура проекта

```text
.
├── app/                     # Основной код приложения
├── google-credentials.json # OAuth2-ключ для Google Sheets
├── .env                     # Переменные окружения (не коммитить)
├── .env.example             # Пример .env
├── requirements.txt         # Зависимости
├── run.py                   # Точка входа
└── wsgi.py                  # WSGI для продакшна
```

---

## ⚙️ Переменные окружения

Все конфигурации описаны в [.env.example](./.env.example).

Минимальные переменные для работы:

```env
SECRET_KEY=your-secret
RECAPTCHA_SITE_KEY=...
RECAPTCHA_SECRET_KEY=...
GEMINI_API_KEY=...
GSHEET_ID=...
GSHEET_CREDENTIALS=google-credentials.json
```

## 🛡️ Безопасность и защита от ботов

* ✅ Google reCAPTCHA v3 (с проверкой action и score)
* ✅ Honeypot поле (`nickname`)
* ✅ JS-токен и таймер заполнения формы
* ✅ Ограничение по IP с Flask-Limiter и Redis
* ✅ Валидация файлов и mime-type

---

## 📈 Интеграции

* 🔗 **Google Sheets API** — для сохранения заявок
* 🤖 **Gemini AI** — для улучшения технического задания
* 🧾 **Pandoc** (опционально) — для преобразования Markdown → DOCX
* 🧰 Fallback через `html2docx` при отсутствии Pandoc