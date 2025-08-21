import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# ---- Setup Database ----
conn = sqlite3.connect("survey_results.db")
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    timestamp TEXT,
    responses TEXT,
    scores TEXT
)
""")
conn.commit()

# ---- Load Questions ----
questions_df = pd.read_csv("questions.csv")
questions = questions_df.to_dict(orient="records")

# Mapping of question indices to gifts
gift_mapping = {
    "Leadership": [6, 16, 27, 43, 65],
    "Administration": [1, 17, 31, 47, 59],
    "Teaching": [2, 18, 33, 61, 73],
    "Knowledge": [9, 24, 39, 68, 79],
    "Wisdom": [3, 19, 48, 62, 74],
    "Prophecy": [10, 25, 40, 54, 69],
    "Discernment": [11, 26, 41, 55, 70],
    "Exhortation": [20, 34, 49, 63, 75],
    "Shepherding": [4, 21, 35, 50, 76],
    "Faith": [12, 28, 42, 56, 80],
    "Evangelism": [5, 36, 51, 64, 77],
    "Apostleship": [13, 29, 44, 57, 71],
    "Service/Helps": [14, 30, 46, 58, 72],
    "Mercy": [7, 22, 37, 52, 66],
    "Giving": [8, 23, 38, 53, 67],
    "Hospitality": [15, 32, 45, 60, 78]
}

st.title("Spiritual Gifts Survey")

name = st.text_input("Your Name")

responses = {}
for q in questions:
    responses[q["id"]] = st.radio(
        f"{q['id']}. {q['question']}",
        [1, 2, 3, 4, 5],
        horizontal=True,
        index=2,
        key=f"q{q['id']}"
    )

if st.button("Submit"):
    # ---- Score calculation ----
    scores = {}
    for gift, q_nums in gift_mapping.items():
        total = sum([responses[q] for q in q_nums])
        scores[gift] = total

    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top3 = sorted_scores[:3]
    bottom3 = sorted_scores[-3:]

    # ---- Save to DB ----
    c.execute("INSERT INTO responses (name, timestamp, responses, scores) VALUES (?, ?, ?, ?)",
              (name, datetime.now().isoformat(), str(responses), str(scores)))
    conn.commit()

    # ---- Results ----
    st.success("✅ Survey submitted successfully!")

    st.subheader("📊 Your Spiritual Gift Scores")
    st.bar_chart(pd.DataFrame(sorted_scores, columns=["Gift", "Score"]).set_index("Gift"))

    # ---- Top 3 ----
    st.subheader("🏆 Your Top 3 Gifts")
    for i, (gift, score) in enumerate(top3, start=1):
        st.markdown(f"""
        <div style='padding:10px; margin:5px; border-radius:10px; background:#e6ffed;'>
            <h3 style='margin:0;'>#{i} – {gift}</h3>
            <p style='font-size:18px; margin:0;'>Score: <b>{score}</b></p>
        </div>
        """, unsafe_allow_html=True)

    # ---- Bottom 3 ----
    st.subheader("📉 Your Bottom 3 Gifts")
    for i, (gift, score) in enumerate(bottom3, start=1):
        st.markdown(f"""
        <div style='padding:10px; margin:5px; border-radius:10px; background:#fff0f0;'>
            <h3 style='margin:0;'>#{i} – {gift}</h3>
            <p style='font-size:18px; margin:0;'>Score: <b>{score}</b></p>
        </div>
        """, unsafe_allow_html=True)
