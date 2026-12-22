# Flaskr — блог на Flask

Учебный блог по официальному руководству Flask (пакеты `auth` и `blog`, SQLite).

## Запуск (Windows)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
flask --app flaskr init-db
flask --app flaskr run --debug
```

Приложение откроется на http://127.0.0.1:5000

## Что доработано

| # | Правка | Где |
|---|--------|-----|
| 1 | Приветствие пользователя рядом с Log Out (`g.user['username']`) | `templates/base.html` |
| 2 | Заголовок поста обязателен: `required` в форме + flash-ошибка над формой | `blog/create.html`, `blog/update.html` |
| 3 | `try/except sqlite3.Error` при вставке поста → `flash(..., 'error')` → redirect на `/create` | `blog.py` |
| 4 | Счётчик постов на главной (`posts\|length`) | `blog/index.html` |
| 5 | Стили flash-сообщений: класс `flash error` по категории сообщения | `base.html`, `static/style.css` |
| 6 | Теги к постам: таблицы `tags` и `post_tags` (многие-ко-многим), теги заранее в `schema.sql`, выбор в форме, показ на главной | `schema.sql`, `blog.py`, `blog/create.html`, `blog/index.html` |

## Пояснения

- `g.user` — текущий пользователь, заполняется в `load_logged_in_user` на каждый запрос.
- `flash()` — кладёт сообщение (с категорией) в сессию, показывается один раз.
- `sqlite3.Error` — базовый класс ошибок SQLite.
- `|length` — Jinja-фильтр, длина списка.
- `required` — HTML-атрибут: браузер не отправит пустое поле.
- `tags` — справочник тегов, `post_tags` — связка пост ↔ тег (многие-ко-многим).
- `GROUP_CONCAT` — собирает теги поста в одну строку, в шаблоне она режется по запятой.
- После изменения `schema.sql` базу нужно пересоздать: `flask --app flaskr init-db` (старые данные удалятся).
