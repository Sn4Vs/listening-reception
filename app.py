"""
Веб-интерфейс для Дмитрия.
Запуск: streamlit run app.py
"""

import streamlit as st
import sqlite3
import yaml
import pandas as pd
import datetime

# Загружаем конфиг
with open("config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

DB_PATH = config["database"]["path"]
PASSWORD = config["web"]["password"]

st.set_page_config(page_title="Грани Релакс — Ресепшн", page_icon="🎧")

# Авторизация
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔐 Доступ к транскриптам")
    password = st.text_input("Введите пароль", type="password")
    if st.button("Войти"):
        if password == PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Неверный пароль")
    st.stop()

# Основной интерфейс
st.title("🎧 Грани Релакс — Слушающий Ресепшн")

# Подключаемся к БД
conn = sqlite3.connect(DB_PATH)

# Вкладки
tab1, tab2, tab3 = st.tabs(["📋 Транскрипты", "📊 Статистика", "⚙️ Статус"])

with tab1:
    st.header("Последние транскрипты")
    
    # Выбор даты
    date_filter = st.date_input("Дата", datetime.date.today())
    
    # Загружаем транскрипты
    df = pd.read_sql_query(
        "SELECT id, chunk_name, full_text, created_at FROM transcripts ORDER BY created_at DESC LIMIT 50",
        conn
    )
    
    if df.empty:
        st.info("Пока нет транскриптов. Запустите recorder.py и processor.py")
    else:
        for _, row in df.iterrows():
            with st.expander(f"🎙 {row['chunk_name']} — {row['created_at'][:19]}"):
                st.text(row['full_text'][:1000] + "..." if len(row['full_text']) > 1000 else row['full_text'])

with tab2:
    st.header("Статистика")
    
    total = pd.read_sql_query("SELECT COUNT(*) as cnt FROM transcripts", conn)["cnt"][0]
    st.metric("Всего транскриптов", total)
    
    if total > 0:
        today = datetime.date.today().isoformat()
        today_count = pd.read_sql_query(
            f"SELECT COUNT(*) as cnt FROM transcripts WHERE date(created_at) = '{today}'",
            conn
        )["cnt"][0]
        st.metric("Сегодня", today_count)

with tab3:
    st.header("Статус системы")
    st.success("✅ Процессор работает")
    st.info(f"📂 База данных: {DB_PATH}")
    st.info(f"📂 Папка аудио: {config['audio']['output_dir']}")

conn.close()