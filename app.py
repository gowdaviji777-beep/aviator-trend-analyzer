import sqlite3
from datetime import datetime, timezone
import pandas as pd
import streamlit as st
import altair as alt

DB = "aviator.db"

def conn():
    return sqlite3.connect(DB, check_same_thread=False)

def init():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS rounds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            multiplier REAL NOT NULL,
            created_at TEXT NOT NULL
        )""")
init()

st.set_page_config(page_title="Aviator Trend Analyzer", page_icon="📊", layout="wide")
st.title("✈️ Aviator Trend Analyzer — V2")
st.caption("Historical statistics only. Past multipliers do not predict the next round.")

with st.form("add_round", clear_on_submit=True):
    value = st.number_input("Enter multiplier", min_value=1.0, value=1.50, step=0.01, format="%.2f")
    submitted = st.form_submit_button("Add multiplier")
    if submitted:
        with conn() as c:
            c.execute("INSERT INTO rounds(multiplier, created_at) VALUES (?, ?)",
                      (float(value), datetime.now(timezone.utc).isoformat()))
        st.success(f"Recorded {value:.2f}x")
        st.rerun()

with conn() as c:
    df = pd.read_sql_query("SELECT id, multiplier, created_at FROM rounds ORDER BY id DESC", c)

if df.empty:
    st.info("No rounds recorded yet. Add your first multiplier above.")
    st.stop()

df["band"] = pd.cut(df["multiplier"], bins=[0, 2, 5, float("inf")],
                    labels=["LOW (<2x)", "MEDIUM (2x–5x)", "HIGH (>5x)"],
                    right=False)
latest = df.iloc[0]["multiplier"]
mean = df["multiplier"].mean()
median = df["multiplier"].median()
maximum = df["multiplier"].max()
a,b,c,d = st.columns(4)
a.metric("Rounds recorded", len(df))
b.metric("Mean", f"{mean:.2f}x")
c.metric("Median", f"{median:.2f}x")
d.metric("Highest", f"{maximum:.2f}x")

st.subheader("Multiplier history")
plot_df = df.iloc[::-1].copy()
chart = alt.Chart(plot_df).mark_line(point=True).encode(
    x=alt.X("id:Q", title="Entry number"),
    y=alt.Y("multiplier:Q", title="Multiplier (x)"),
    tooltip=["id", "multiplier", "created_at"]
).interactive()
st.altair_chart(chart, use_container_width=True)

st.subheader("Historical multiplier bands")
dist = df["band"].value_counts().rename_axis("Band").reset_index(name="Rounds")
dist["Percent"] = (dist["Rounds"] / len(df) * 100).round(1)
st.bar_chart(dist.set_index("Band")["Rounds"])
st.dataframe(dist, use_container_width=True, hide_index=True)

st.subheader("Recent rounds")
st.dataframe(df[["id","multiplier","band","created_at"]].head(50), use_container_width=True, hide_index=True)

low = 0
for x in df["multiplier"].tolist():
    if x < 2: low += 1
    else: break
high = 0
for x in df["multiplier"].tolist():
    if x > 5: high += 1
    else: break
x,y = st.columns(2)
x.metric("Current LOW streak", low)
y.metric("Current HIGH streak", high)

csv = df.to_csv(index=False).encode("utf-8")
st.download_button("Download history as CSV", csv, "aviator_history.csv", "text/csv")

if st.button("Delete all recorded history"):
    with conn() as c:
        c.execute("DELETE FROM rounds")
    st.warning("History deleted.")
    st.rerun()
