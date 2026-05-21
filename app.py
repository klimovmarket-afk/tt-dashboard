import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go

# ======================================================
# PAGE
# ======================================================

st.set_page_config(
    page_title="TT Dashboard",
    layout="wide"
)

st.title("Портфель технических требований")

# ======================================================
# HELPERS
# ======================================================

def normalize_date(value):

    if value is None:
        return None

    if pd.isna(value):
        return None

    try:
        return pd.to_datetime(value).strftime(
            "%Y-%m-%d"
        )

    except:
        return None


def normalize_text(value):

    if value is None:
        return None

    if pd.isna(value):
        return None

    value = str(value).strip()

    if value.lower() in [
        "",
        "none",
        "nan",
        "nat"
    ]:
        return None

    return value


def normalize_float(value):

    if value is None:
        return None

    if pd.isna(value):
        return None

    try:
        return float(value)

    except:
        return None


def format_date(value):

    if value is None:
        return ""

    if pd.isna(value):
        return ""

    try:
        return pd.to_datetime(value).strftime(
            "%d.%m.%Y"
        )

    except:
        return ""

# ======================================================
# LOAD SQLITE
# ======================================================

@st.cache_data(ttl=3)
def load_data():

    conn = sqlite3.connect(
        "tt_dashboard.db"
    )

    df = pd.read_sql_query(
        "SELECT * FROM tasks",
        conn
    )

    conn.close()

    return df

try:

    df = load_data()

except Exception as e:

    st.error(
        f"Ошибка SQLite: {e}"
    )

    st.stop()

# ======================================================
# EMPTY
# ======================================================

if df.empty:

    st.warning(
        "Таблица tasks пустая"
    )

    st.stop()

# ======================================================
# REQUIRED COLUMNS
# ======================================================

required_columns = [

    "id",
    "name",
    "status",
    "created_date",
    "deadline_date",
    "planned_start",
    "planned_end",
    "priority",
    "estimated_hours",
    "comment"

]

for col in required_columns:

    if col not in df.columns:
        df[col] = None

# ======================================================
# TYPES
# ======================================================

df["id"] = df["id"].astype(str)

# ======================================================
# DATE CONVERSION
# ======================================================

date_columns = [

    "created_date",
    "deadline_date",
    "planned_start",
    "planned_end"

]

for col in date_columns:

    df[col] = pd.to_datetime(
        df[col],
        errors="coerce"
    )

# ======================================================
# NUMBERS
# ======================================================

df["estimated_hours"] = pd.to_numeric(
    df["estimated_hours"],
    errors="coerce"
)

# ======================================================
# GANTT DATES
# ======================================================

# Сам гант:
# planned_start / planned_end
# если их нет -> created/deadline

df["gantt_start"] = df[
    "planned_start"
].combine_first(
    df["created_date"]
)

df["gantt_end"] = df[
    "planned_end"
].combine_first(
    df["deadline_date"]
)

# ======================================================
# HOVER ДЛЯ ГАНТА
# ======================================================

# Именно эти даты должны
# показываться у полоски Ганта

df["hover_gantt_start"] = df[
    "gantt_start"
].apply(format_date)

df["hover_gantt_end"] = df[
    "gantt_end"
].apply(format_date)

# ======================================================
# HOVER ДЛЯ РИСОК
# ======================================================

# Эти даты только для рисок

df["hover_start"] = df[
    "created_date"
].apply(format_date)

df["hover_end"] = df[
    "deadline_date"
].apply(format_date)

# ======================================================
# SIDEBAR
# ======================================================

st.sidebar.header("Фильтры")

search_text = st.sidebar.text_input(
    "Поиск"
)

task_options = sorted(
    df["name"].dropna().unique()
)

selected_tasks = st.sidebar.multiselect(

    "Конкретные задачи",

    options=task_options,

    default=task_options

)

status_options = sorted(
    df["status"].dropna().unique()
)

selected_statuses = st.sidebar.multiselect(

    "Статусы",

    options=status_options,

    default=status_options

)

priority_options = sorted(
    df["priority"].dropna().unique()
)

selected_priorities = st.sidebar.multiselect(

    "Приоритет",

    options=priority_options,

    default=priority_options

)

show_overdue = st.sidebar.checkbox(
    "Только просроченные"
)

show_unplanned = st.sidebar.checkbox(
    "Только без планирования"
)

show_active_only = st.sidebar.checkbox(
    "Только активные"
)

show_today = st.sidebar.checkbox(
    "Только задачи на сегодня"
)

max_hours = st.sidebar.slider(

    "Максимум часов",

    min_value=0,

    max_value=2000,

    value=2000,

    step=10

)

date_range = st.sidebar.date_input(
    "Диапазон дат",
    value=[]
)

# ======================================================
# TIME SCALE
# ======================================================

time_scale = st.sidebar.radio(

    "Масштаб времени",

    [

        "2 недели",
        "Месяц",
        "Квартал",
        "Год",
        "Пользовательский"

    ]

)

# ======================================================
# FILTERING
# ======================================================

df_filtered = df.copy()

# SEARCH

if search_text:

    df_filtered = df_filtered[

        df_filtered["name"].str.contains(
            search_text,
            case=False,
            na=False
        )

    ]

# TASKS

if selected_tasks:

    df_filtered = df_filtered[

        df_filtered["name"].isin(
            selected_tasks
        )

    ]

# STATUS

if selected_statuses:

    df_filtered = df_filtered[

        df_filtered["status"].isin(
            selected_statuses
        )

    ]

# PRIORITY

if selected_priorities:

    df_filtered = df_filtered[

        df_filtered["priority"].isin(
            selected_priorities
        )

    ]

# OVERDUE

if show_overdue:

    df_filtered = df_filtered[

        (
            df_filtered["deadline_date"]
            < pd.Timestamp.today()
        )

        &

        (
            df_filtered["status"]
            != "Завершено"
        )

    ]

# UNPLANNED

if show_unplanned:

    df_filtered = df_filtered[

        df_filtered["planned_start"].isna()

    ]

# ACTIVE

if show_active_only:

    df_filtered = df_filtered[

        df_filtered["status"]
        != "Завершено"

    ]

# TODAY

if show_today:

    today = pd.Timestamp.today()

    df_filtered = df_filtered[

        (
            df_filtered["gantt_start"]
            <= today
        )

        &

        (
            df_filtered["gantt_end"]
            >= today
        )

    ]

# HOURS

df_filtered = df_filtered[

    df_filtered["estimated_hours"]
    .fillna(0)
    <= max_hours

]

# DATE RANGE

if len(date_range) == 2:

    start_date = pd.Timestamp(
        date_range[0]
    )

    end_date = pd.Timestamp(
        date_range[1]
    )

    df_filtered = df_filtered[

        (
            df_filtered["gantt_start"]
            >= start_date
        )

        &

        (
            df_filtered["gantt_end"]
            <= end_date
        )

    ]

# ======================================================
# KPI
# ======================================================

st.subheader("KPI")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Всего ТТ",
    len(df_filtered)
)

col2.metric(

    "Просрочено",

    len(

        df_filtered[

            (
                df_filtered["deadline_date"]
                < pd.Timestamp.today()
            )

            &

            (
                df_filtered["status"]
                != "Завершено"
            )

        ]

    )

)

col3.metric(

    "В процессе выполнения",

    len(

        df_filtered[

            df_filtered["status"]
            == "В процессе выполнения"

        ]

    )

)

col4.metric(

    "Без планирования",

    len(

        df_filtered[

            df_filtered["planned_start"]
            .isna()

        ]

    )

)
# ======================================================
# TIME WINDOW
# ======================================================

today = pd.Timestamp.today()

if time_scale == "2 недели":

    timeline_start = today - pd.Timedelta(days=7)
    timeline_end = today + pd.Timedelta(days=7)

elif time_scale == "Месяц":

    timeline_start = today - pd.Timedelta(days=15)
    timeline_end = today + pd.Timedelta(days=15)

elif time_scale == "Квартал":

    timeline_start = today - pd.Timedelta(days=45)
    timeline_end = today + pd.Timedelta(days=45)

elif time_scale == "Год":

    timeline_start = today - pd.Timedelta(days=180)
    timeline_end = today + pd.Timedelta(days=180)

else:

    if len(date_range) == 2:

        timeline_start = pd.Timestamp(
            date_range[0]
        )

        timeline_end = pd.Timestamp(
            date_range[1]
        )

    else:

        timeline_start = today - pd.Timedelta(days=30)

        timeline_end = today + pd.Timedelta(days=30)

# ======================================================
# GANTT
# ======================================================

st.subheader("Диаграмма Ганта")

try:

    gantt_df = df_filtered.copy()

    gantt_df = gantt_df[

        gantt_df["gantt_start"].notna()

        &

        gantt_df["gantt_end"].notna()

    ]

    # ==================================================
    # MAIN GANTT
    # ==================================================

    fig = px.timeline(

        gantt_df,

        x_start="gantt_start",

        x_end="gantt_end",

        y="name",

        color="status",
        
        range_x=[
        timeline_start,
        timeline_end
        ],

        custom_data=[

            "name",
            "hover_gantt_start",
            "hover_gantt_end"

        ]

    )

    # ==================================================
    # HOVER ДЛЯ ГАНТА
    # ==================================================

    fig.update_traces(

        width=0.32,

        hovertemplate=
        "<b>%{customdata[0]}</b><br><br>" +
        "Плановая дата начала: %{customdata[1]}<br>" +
        "Плановая дата окончания: %{customdata[2]}" +
        "<extra></extra>"

    )

    # ==================================================
    # РИСКА НАЧАЛА
    # ==================================================

    fig.add_trace(

        go.Scatter(

            x=gantt_df["created_date"],

            y=gantt_df["name"],

            mode="markers",

            marker=dict(

                symbol="line-ns",

                size=8,

                color="#27ae60",

                line=dict(
                    width=2,
                    color="#27ae60"
                )

            ),

            name="Дата создания",

            customdata=gantt_df[
                "hover_start"
            ],

            hovertemplate=
            "<b>Дата заведения задачи в 1С</b><br>" +
            "%{customdata}" +
            "<extra></extra>"

        )

    )

    # ==================================================
    # РИСКА ДЕДЛАЙНА
    # ==================================================

    fig.add_trace(

        go.Scatter(

            x=gantt_df["deadline_date"],

            y=gantt_df["name"],

            mode="markers",

            marker=dict(

                symbol="line-ns",

                size=8,

                color="#e74c3c",

                line=dict(
                    width=2,
                    color="#e74c3c"
                )

            ),

            name="Срок исполнения",

            customdata=gantt_df[
                "hover_end"
            ],

            hovertemplate=
            "<b>Дедлайн задачи в 1С</b><br>" +
            "%{customdata}" +
            "<extra></extra>"

        )

    )

    # ==================================================
    # TODAY LINE
    # ==================================================

    fig.add_vline(

        x=pd.Timestamp.today(),

        line_width=1,

        line_dash="dash",

        line_color="black"

    )

    # ==================================================
    # AXIS
    # ======================================================

    fig.update_yaxes(
        autorange="reversed"
    )

    # ======================================================
    # LAYOUT
    # ======================================================

    fig.update_layout(

        height=max(
            500,
            len(gantt_df) * 24
        ),

        bargap=0.55,

        hovermode="closest",

        plot_bgcolor="white",

        paper_bgcolor="white",

        margin=dict(
            l=20,
            r=20,
            t=40,
            b=20
        )

    )

    fig.update_xaxes(

        showgrid=True,

        gridwidth=1,

        gridcolor="#f0f0f0"

    )

    fig.update_yaxes(
        showgrid=False
    )

    st.plotly_chart(

        fig,

        width="stretch",

        config={
            "scrollZoom": True
        }

    )

except Exception as e:

    st.error(
        f"Ошибка построения диаграммы: {e}"
    )

# ======================================================
# PLAN EDITOR
# ======================================================

st.subheader("Планирование")

editable_columns = [

    "id",
    "name",
    "status",
    "planned_start",
    "planned_end",
    "priority",
    "estimated_hours",
    "comment"

]

editable_df = df_filtered[
    editable_columns
].copy()

editable_df["id"] = editable_df[
    "id"
].astype(str)

# ======================================================
# DATA EDITOR
# ======================================================

edited_df = st.data_editor(

    editable_df,

    width="stretch",

    height=500,

    hide_index=True,

    num_rows="fixed",

    key="planning_editor",

    column_config={

        "id": st.column_config.TextColumn(
            "ID",
            disabled=True
        ),

        "name": st.column_config.TextColumn(
            "Наименование",
            disabled=True
        ),

        "status": st.column_config.TextColumn(
            "Статус",
            disabled=True
        ),

        "planned_start": st.column_config.DateColumn(
            "Плановая дата начала",
            format="DD.MM.YYYY"
        ),

        "planned_end": st.column_config.DateColumn(
            "Плановая дата окончания",
            format="DD.MM.YYYY"
        ),

        "estimated_hours": st.column_config.NumberColumn(
            "Трудоемкость",
            min_value=0,
            step=1
        )

    }

)

# ======================================================
# SAVE
# ======================================================

if st.button(
    "Сохранить изменения",
    type="primary"
):

    try:

        conn = sqlite3.connect(
            "tt_dashboard.db"
        )

        cursor = conn.cursor()

        save_df = edited_df.copy()

        updated_rows = 0

        for _, row in save_df.iterrows():

            task_id = str(
                row["id"]
            ).strip()

            planned_start = normalize_date(
                row["planned_start"]
            )

            planned_end = normalize_date(
                row["planned_end"]
            )

            priority = normalize_text(
                row["priority"]
            )

            comment = normalize_text(
                row["comment"]
            )

            estimated_hours = normalize_float(
                row["estimated_hours"]
            )

            cursor.execute(

                """

                UPDATE tasks

                SET

                    planned_start = ?,
                    planned_end = ?,
                    priority = ?,
                    estimated_hours = ?,
                    comment = ?

                WHERE id = ?

                """,

                (

                    planned_start,
                    planned_end,
                    priority,
                    estimated_hours,
                    comment,
                    task_id

                )

            )

            updated_rows += cursor.rowcount

        conn.commit()

        conn.close()

        load_data.clear()

        st.success(
            f"Сохранено записей: {updated_rows}"
        )

        st.rerun()

    except Exception as e:

        st.error(
            f"Ошибка сохранения: {e}"
        )

# ======================================================
# TABLE
# ======================================================

st.subheader("Таблица задач")

view_df = df_filtered.copy()

view_df.index = range(
    1,
    len(view_df) + 1
)

st.dataframe(

    view_df,

    width="stretch",

    height=500

)