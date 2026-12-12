import streamlit as st
import json
import os
import csv

st.set_page_config(page_title="RuStore Review Analyzer", page_icon="📊", layout="wide")

APP_ID = "com.duolingo"

# --- Функции загрузки и сохранения ---
def load_mock_reviews():
    if not os.path.exists("mock_reviews.json"):
        st.error("Файл mock_reviews.json не найден. Создайте его с данными.")
        return []
    try:
        with open("mock_reviews.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        st.error("Ошибка: mock_reviews.json содержит некорректный JSON.")
        return []

@st.cache_data
def get_reviews_by_app_id(app_id: str):
    all_reviews = load_mock_reviews()
    return [r for r in all_reviews if r.get("app_id") == app_id]

def save_to_csv(reviews, filename="reviews.csv"):
    if not reviews:
        return
    fieldnames = ["app_id", "review_id", "rating", "title", "text", "author", "date", "version"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(reviews)

# --- Инициализация session_state ---
if "reviews" not in st.session_state:
    st.session_state.reviews = None
if "min_rating" not in st.session_state:
    st.session_state.min_rating = 1
if "search_term" not in st.session_state:
    st.session_state.search_term = ""

# --- Заголовок и описание ---
st.subheader("📊 RuStore Review Analyzer")
st.caption(f"Анализ отзывов для приложения: `{APP_ID}` (учебный проект)")
st.info("Данные загружаются один раз. Меняйте фильтры — отзывы обновляются мгновенно.")

# --- Загрузка данных (один раз) ---
if st.session_state.reviews is None:
    with st.spinner("Загружаем и обрабатываем данные…"):
        st.session_state.reviews = get_reviews_by_app_id(APP_ID)
        save_to_csv(st.session_state.reviews)
    st.success(f"✅ Загружено {len(st.session_state.reviews)} отзывов. Данные сохранены в `reviews.csv`.")

reviews = st.session_state.reviews

if not reviews:
    st.warning("Отзывов не найдено.")
else:
    # --- Дашборд ---
    total = len(reviews)
    avg_rating = sum(r["rating"] for r in reviews) / total
    col1, col2, col3 = st.columns(3)
    col1.metric("Всего отзывов", total)
    col2.metric("Средний рейтинг", f"{avg_rating:.2f}")
    counts = {1:0, 2:0, 3:0, 4:0, 5:0}
    for r in reviews:
        counts[r["rating"]] += 1
    most_common = max(counts, key=counts.get)
    col3.metric("Самая частая оценка", f"★ {most_common}")
    st.divider()

    # --- Фильтры с уникальными key ---
    st.session_state.min_rating = st.slider(
        "Минимальный рейтинг для отображения",
        1, 5,
        value=st.session_state.min_rating,
        key="min_rating_slider"
    )

    st.session_state.search_term = st.text_input(
        "Поиск по тексту отзыва",
        value=st.session_state.search_term,
        key="search_term_input"
    )

    filtered_reviews = [
        r for r in reviews
        if r["rating"] >= st.session_state.min_rating
        and (not st.session_state.search_term or st.session_state.search_term.lower() in r["text"].lower())
    ]

    if not filtered_reviews:
        st.warning("По заданным фильтрам отзывов не найдено.")
    else:
        # --- Карточки отзывов ---
        for r in filtered_reviews:
            color_map = {"success": "#2ecc71", "warning": "#f1c40f", "error": "#e74c3c"}
            status = "success" if r["rating"] >= 4 else ("warning" if r["rating"] == 3 else "error")
            color = color_map[status]

            st.markdown(f"""
                <div style="border-left: 6px solid {color}; padding: 16px; background: #fafafa; border-radius: 10px; margin-bottom: 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                        <span style="font-size: 1.3em; font-weight: 700; color: #222;">{r['title']}</span>
                        <span style="font-size: 1.1em; font-weight: bold; color: {color};">★ {r['rating']}</span>
                    </div>
                    <p style="margin: 12px 0 8px 0; line-height: 1.5; color: #444;">{r['text']}</p>
                    <small style="color: #888;">👤 {r['author']} | 📅 {r['date']} | 📱 Версия {r['version']}</small>
                </div>
            """, unsafe_allow_html=True)

st.divider()
st.caption("Проект: анализ отзывов RuStore (учебная версия). Данные — моковые.")