# TT Dashboard

Интерактивный dashboard для управления техническими требованиями 1С.

## Возможности

- Импорт задач из Excel
- SQLite база данных
- Диаграмма Ганта
- Inline editing
- KPI аналитика
- Фильтрация задач
- Планирование загрузки

## Стек

- Python
- Streamlit
- SQLite
- Plotly
- Pandas

## Структура проекта

```text
TT_Dashboard/
│
├── app.py
├── sync.py
├── requirements.txt
├── README.md
```

## Установка

```bash
pip install -r requirements.txt
```

## Синхронизация Excel

```bash
python sync.py
```

## Запуск dashboard

```bash
streamlit run app.py
```

## Автор

Игорь Климов