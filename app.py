import json
import sqlite3

import pandas as pd
import streamlit as st

ORDER = ["urgent", "action", "information", "promotion"]

st.set_page_config(page_title="MailBrief", layout="wide")
st.title("MailBrief: Email Report")

connection = sqlite3.connect("data/mailbrief.db")
df = pd.read_sql_query("SELECT * FROM emails", connection)
connection.close()

df["category"] = df["category"].fillna("needs_review")
df["action_items"] = df["action_items"].apply(lambda x: ", ".join(json.loads(x)))
df["deadline"] = df["deadline"].fillna("")

# category counts
columns = st.columns(len(ORDER))
for column, name in zip(columns, ORDER):
    column.metric(name.title(), int((df["category"] == name).sum()))

# filter
options = ORDER + ["needs_review"]
selected = st.multiselect("Show categories", options, default=options)

# urgent first, newest first within each category
df["rank"] = df["category"].apply(options.index)
view = df[df["category"].isin(selected)].sort_values(
    ["rank", "date"], ascending=[True, False]
)

st.dataframe(
    view[["category", "sender", "subject", "summary", "action_items", "deadline"]],
    hide_index=True,
)

st.subheader("Upcoming deadlines")
deadlines = view[view["deadline"] != ""].sort_values("deadline")
if deadlines.empty:
    st.write("No deadlines found.")
else:
    st.dataframe(deadlines[["deadline", "subject", "action_items"]], hide_index=True)