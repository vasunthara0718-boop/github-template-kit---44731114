"""Step 1: upload a CSV and preview it. No validation and no AI yet."""
from pathlib import Path

import pandas as pd
import streamlit as st

SAMPLE_CSV = Path(__file__).parent / "data" / "monthly_expenses.csv"

st.set_page_config(page_title="Expense Budget Advisor", page_icon="💰")
st.title("💰 Personal Expense Budget Advisor")
st.caption("Step 1: upload and preview")

uploaded = st.file_uploader("Upload monthly_expenses.csv", type=["csv"])
use_sample = st.checkbox("Use the sample CSV", disabled=uploaded is not None)

if uploaded is not None:
    source = uploaded
elif use_sample:
    source = SAMPLE_CSV
else:
    st.info("Upload a CSV, or tick 'Use the sample CSV' to begin.")
    st.stop()

df = pd.read_csv(source)

st.subheader("Data preview")
st.dataframe(df)
st.write(f"Rows: {len(df)}  |  Columns: {', '.join(df.columns)}")
