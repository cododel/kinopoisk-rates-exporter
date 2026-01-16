<h1 align="center">
  <br>
  🎬 Kinopoisk Rates Exporter
  <br>
</h1>

<p align="center">
  <strong>Экспортируйте свои оценки с Кинопоиска в CSV</strong>
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#cookies">Cookies</a> •
  <a href="#contributing">Contributing</a> •
  <a href="#license">License</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-blue?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="License: MIT">
  <img src="https://img.shields.io/badge/code%20style-black-000000?style=flat-square" alt="Code style: black">
</p>

---

## ✨ Features

- 📥 **Полный экспорт** — Получите все ваши оценки фильмов и сериалов
- 🔄 **Автопагинация** — Автоматически обходит все страницы с оценками
- 🍪 **Поддержка cookies** — Обход капчи через сессионные куки
- 📊 **Прогресс-бар** — Отслеживание прогресса в реальном времени
- 🛡️ **Обнаружение капчи** — Понятные сообщения об ошибках
- 📝 **CSV формат** — Удобный формат для анализа и импорта

## 📦 Installation

### С помощью [uv](https://github.com/astral-sh/uv) (рекомендуется)

```bash
# Клонируйте репозиторий
git clone https://github.com/cododel/kinopoisk-rates-exporter.git
cd kinopoisk-rates-exporter

# Установите зависимости
uv sync
```

### С помощью pip

```bash
git clone https://github.com/cododel/kinopoisk-rates-exporter.git
cd kinopoisk-rates-exporter
pip install -e .
```

## 🚀 Usage

### Базовый экспорт

```bash
uv run kp-export export <USER_ID>
```

> 💡 **Где найти USER_ID?**  
> Ваш ID находится в URL профиля: `kinopoisk.ru/user/123456789/` → `123456789`

### С указанием выходного файла

```bash
uv run kp-export export <USER_ID> --output my_ratings.csv
```

### С cookies (для обхода капчи)

```bash
uv run kp-export export <USER_ID> --cookies "cookie1=value1; cookie2=value2"
```

Или из JSON файла:

```bash
uv run kp-export export <USER_ID> --cookies-file cookies.json
```

## 🍪 Cookies

Кинопоиск может запросить капчу при автоматических запросах. Для обхода необходимо предоставить сессионные cookies.

### Как получить cookies

<details>
<summary><strong>Chrome / Edge</strong></summary>

1. Откройте [Кинопоиск](https://www.kinopoisk.ru) и войдите в аккаунт
2. Нажмите `F12` для открытия DevTools
3. Перейдите на вкладку **Application**
4. В левой панели: **Cookies** → `https://www.kinopoisk.ru`
5. Скопируйте все cookies в формате `name=value; name2=value2`

</details>

<details>
<summary><strong>Firefox</strong></summary>

1. Откройте [Кинопоиск](https://www.kinopoisk.ru) и войдите в аккаунт
2. Нажмите `F12` для открытия DevTools
3. Перейдите на вкладку **Storage**
4. Разверните **Cookies** → `https://www.kinopoisk.ru`
5. Скопируйте cookies

</details>

<details>
<summary><strong>Расширения браузера</strong></summary>

Используйте удобные расширения:
- [EditThisCookie](https://chrome.google.com/webstore/detail/editthiscookie) (Chrome)
- [Cookie-Editor](https://addons.mozilla.org/en-US/firefox/addon/cookie-editor/) (Firefox)

Эти расширения позволяют экспортировать cookies напрямую в JSON.

</details>

## 📄 Output Format

Экспортированный CSV содержит следующие колонки:

| Колонка | Описание |
|---------|----------|
| `title_ru` | Русское название |
| `title_orig` | Оригинальное название |
| `year` | Год выпуска |
| `rating` | Ваша оценка (1-10) |
| `date` | Дата и время оценки |
| `film_url` | Ссылка на Кинопоиске |
| `film_id` | ID фильма в базе Кинопоиска |

## 🛠️ Development

```bash
# Установка в режиме разработки
uv sync

# Форматирование кода
black kinopoisk_rates_exporter/

# Линтинг
ruff check kinopoisk_rates_exporter/
```

## 🤝 Contributing

Contributions приветствуются! Пожалуйста:

1. Форкните репозиторий
2. Создайте ветку для фичи (`git checkout -b feature/amazing-feature`)
3. Закоммитьте изменения (`git commit -m 'Add amazing feature'`)
4. Запушьте ветку (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## 📋 Roadmap

- [ ] Экспорт в JSON формат
- [ ] Фильтрация по дате/оценке
- [ ] Поддержка экспорта списков "Буду смотреть"
- [ ] Интеграция с Letterboxd
- [ ] Docker образ

## ⚠️ Disclaimer

Этот инструмент предназначен только для личного использования. Уважайте Terms of Service Кинопоиска и не злоупотребляйте автоматическими запросами.

## 📜 License

Распространяется под лицензией MIT. См. файл [LICENSE](LICENSE) для подробностей.

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/cododel">cododel</a>
</p>
