# 🔌 План перехода на реальный API RuStore

## Шаг 1. Установить зависимости

В терминале выполнить:

```bash
pip install requests python-dotenv
```

## Шаг 2. Настроить токен

1. Создать в корне проекта файл .env.
2. Записать туда одну строку:

```env
RUSTORE_API_TOKEN=ваш_реальный_токен_от_api
```

3. Добавить .env в .gitignore, чтобы токен никогда не попал в репозиторий.

 Важно: никогда не хранить токены прямо в коде.

## Шаг 3. Подготовить блок инициализации API

В файле web_scraper_app.py сразу после импортов (после import csv, но до всех def ...) вставить этот код:

```python
import os
from dotenv import load_dotenv
import requests

# Загрузить ключ из файла .env
load_dotenv()
API_TOKEN = os.getenv("RUSTORE_API_TOKEN")

# Если ключа нет — сразу остановить скрипт, чтобы не было ошибок дальше
if not API_TOKEN:
    st.error("❌ Не найден RUSTORE_API_TOKEN! Проверьте, что файл .env существует и лежит рядом со скриптом.")
    st.stop()

BASE_URL = "https://api.rustore.ru/reviews"
```

# Шаг 4. Заменить функцию загрузки отзывов

Найти в коде функцию load_mock_reviews и полностью удалить её. Вместо неё вставить новую функцию load_real_reviews:

```python
def load_real_reviews(app_id: str, limit=100):  # Функция загружает отзывы через реальный API с пагинацией
    headers = {"Authorization": f"Bearer {API_TOKEN}"}
    all_items = []
    offset = 0

    while True:
        params = {"app_id": app_id, "limit": limit, "offset": offset}
        # Вызовет ошибку, если API вернул 4xx или 5xx
        try:
            resp = requests.get(BASE_URL, headers=headers, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Ошибка связи с API: {e}")
            break

        reviews_page = data.get("reviews", [])
        if not reviews_page:
            break

        normalized = [  # Привести данные к тому же формату, который ждёт интерфейс (карточки, дашборд)
            {
                "app_id": item.get("app_id", app_id),
                "review_id": item.get("id"),
                "rating": item.get("rating"),
                "title": item.get("title", "Без заголовка"),
                "text": item.get("text", "Текст отзыва отсутствует"),
                "author": item.get("author", "Аноним"),
                "date": item.get("created_at", "Дата неизвестна"),
                "version": item.get("version", "Версия неизвестна"),
            }
            for item in reviews_page
        ]
        
        clean_reviews = [r for r in normalized if r.get("rating") is not None]  # Защита: оставляет только отзывы, у которых есть рейтинг (иначе сломается средний рейтинг)
        all_items.extend(clean_reviews)

        if len(reviews_page) < limit:   # Если страница меньше лимита — значит, это была последняя страница
            break
        offset += limit

    return all_items
```

# Шаг 5. Обновить функцию получения отзывов

Найти функцию get_reviews_by_app_id и заменить её на этот вариант. Теперь она будет вызывать реальный сборщик вместо чтения JSON-файла.

```python
@st.cache_data(ttl=3600)    # Данные будут храниться в кэше 1 час, чтобы не дёргать API при каждом клике
def get_reviews_by_app_id(app_id: str):
    all_reviews = load_real_reviews(app_id)    # Вызвать новую функцию вместо load_mock_reviews
    return all_reviews
```

# Чек-лист перед запуском

- Установлены зависимости: requests, python-dotenv
- Файл .env создан и лежит рядом с web_scraper_app.py
- В .env записано: RUSTORE_API_TOKEN=... (без пробелов и кавычек)
- .env добавлен в .gitignore
- Функция load_mock_reviews удалена, вместо неё вставлена load_real_reviews