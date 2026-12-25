"""Personal Expense Budget Advisor (AI-07)

Streamlit UI + Pandas for all numbers + Groq LLM for categories and advice only.
Critical rule: totals and the budget gap are ALWAYS calculated with pandas.
The LLM never calculates; its output is checked for numbers it was not given.
"""
import json
import os
import re
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
PROMPT_DIR = BASE_DIR / "prompts"
SAMPLE_CSV = BASE_DIR / "data" / "monthly_expenses.csv"

REQUIRED_COLUMNS = ["date", "description", "amount", "payment_mode", "category"]
CATEGORIES = ["Food", "Travel", "Bills", "Shopping", "Health", "Other"]
PAYMENT_MODES = {"UPI": "UPI", "CARD": "Card", "CASH": "Cash"}
DEFAULT_MODEL = "openai/gpt-oss-120b"
BATCH_SIZE = 40
MAX_SUMMARY_WORDS = 120


class AIError(Exception):
    """Raised when the Groq call fails or returns unusable output."""


# --------------------------------------------------------------------------
# Config helpers
# --------------------------------------------------------------------------
def get_setting(name, default=None):
    """Read from Streamlit secrets first, then environment / .env."""
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:  # no secrets file locally
        pass
    return os.getenv(name, default)


def load_prompt(filename):
    return (PROMPT_DIR / filename).read_text(encoding="utf-8")


def get_client(api_key):
    from groq import Groq  # imported lazily so the UI still loads without it

    return Groq(api_key=api_key)


# --------------------------------------------------------------------------
# Privacy: keep UPI IDs / account numbers out of the data
# --------------------------------------------------------------------------
UPI_PATTERN = re.compile(r"[\w.\-]{2,}@[A-Za-z]{2,}")
LONG_NUMBER_PATTERN = re.compile(r"(?:\d[ -]?){9,}\d")


def mask_sensitive(text):
    text = UPI_PATTERN.sub("[UPI-ID]", text)
    return LONG_NUMBER_PATTERN.sub("[NUMBER]", text)


# --------------------------------------------------------------------------
# CSV reading and validation (pandas only)
# --------------------------------------------------------------------------
def read_csv(source):
    """Return (DataFrame, error_message)."""
    try:
        df = pd.read_csv(source, dtype=str, keep_default_na=False)
    except pd.errors.EmptyDataError:
        return None, "The file is empty."
    except (pd.errors.ParserError, UnicodeDecodeError):
        return None, "The file could not be read as a CSV. Please check the format."
    if df.empty:
        return None, "The file has headers but no expense rows."
    return df, None


def validate_and_clean(raw):
    """Return (clean_df, list_of_errors, list_of_warnings)."""
    errors, warnings = [], []
    df = raw.copy()
    df.columns = [c.strip().lower() for c in df.columns]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return None, [f"Missing required column(s): {', '.join(missing)}. "
                      f"Expected: {', '.join(REQUIRED_COLUMNS)}."], warnings
    df = df[REQUIRED_COLUMNS].copy()
    for col in REQUIRED_COLUMNS:
        df[col] = df[col].astype(str).str.strip()

    # description
    blank_desc = df["description"] == ""
    if blank_desc.any():
        rows = (df.index[blank_desc] + 2).tolist()[:5]
        errors.append(f"{blank_desc.sum()} row(s) have an empty description (e.g. file rows {rows}).")
    df["description"] = df["description"].map(mask_sensitive)

    # amount
    amounts = pd.to_numeric(df["amount"].str.replace(",", "", regex=False), errors="coerce")
    bad_amt = amounts.isna()
    if bad_amt.any():
        rows = (df.index[bad_amt] + 2).tolist()[:5]
        errors.append(f"{bad_amt.sum()} row(s) have a missing or non-numeric amount (e.g. file rows {rows}).")
    df["amount"] = amounts

    # date
    dates = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
    bad_date = dates.isna()
    if bad_date.any():
        rows = (df.index[bad_date] + 2).tolist()[:5]
        errors.append(f"{bad_date.sum()} row(s) have a date that is not YYYY-MM-DD (e.g. file rows {rows}).")
    df["date"] = dates

    # payment mode
    modes = df["payment_mode"].str.upper().map(PAYMENT_MODES)
    bad_mode = modes.isna()
    if bad_mode.any():
        rows = (df.index[bad_mode] + 2).tolist()[:5]
        errors.append(f"{bad_mode.sum()} row(s) have a payment_mode other than UPI / Card / Cash "
                      f"(e.g. file rows {rows}).")
    df["payment_mode"] = modes

    if errors:
        return None, errors, warnings

    # category: keep valid ones (case-insensitive), blank out anything else
    lookup = {c.lower(): c for c in CATEGORIES}
    cats = df["category"].str.lower().map(lookup)
    unrecognised = (df["category"] != "") & cats.isna()
    if unrecognised.any():
        warnings.append(f"{unrecognised.sum()} row(s) had an unrecognised category and will be re-categorised by AI.")
    df["category"] = cats.fillna("")
    df["category_source"] = df["category"].map(lambda c: "provided" if c else "")
    return df.reset_index(drop=True), errors, warnings


# --------------------------------------------------------------------------
# Groq helpers
# --------------------------------------------------------------------------
def call_json(client, model, system_prompt, payload, attempts=2):
    """Call Groq in JSON mode and return a parsed dict. Raises AIError."""
    last_problem = "no response"
    for _ in range(attempts):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
                ],
                temperature=0,
                max_tokens=1500,
                response_format={"type": "json_object"},
            )
        except Exception as exc:  # network, auth, rate limit, model not found...
            raise AIError(f"Groq API error: {exc}") from exc
        # Groq normally returns a string. Some compatible gateways return
        # structured content blocks, so normalise both forms before parsing.
        message = resp.choices[0].message
        raw_content = getattr(message, "content", None)
        if isinstance(raw_content, list):
            parts = []
            for part in raw_content:
                if isinstance(part, dict):
                    parts.append(str(part.get("text", "")))
                else:
                    parts.append(str(getattr(part, "text", part)))
            text = "".join(parts).strip()
        else:
            text = str(raw_content or "").strip()
        # Accept fenced JSON from compatible models without weakening validation.
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE).strip()
        try:
            data = json.loads(text)
            if isinstance(data, dict):
                return data
            last_problem = "response was not a JSON object"
        except json.JSONDecodeError:
            last_problem = "response was not valid JSON"
    raise AIError(f"The AI returned unusable output ({last_problem}).")


def _numbers(text):
    found = set()
    for m in re.findall(r"\d[\d,]*(?:\.\d+)?", text):
        try:
            found.add(round(float(m.replace(",", "")), 1))
        except ValueError:
            pass
    return found


def numbers_grounded(output_text, source_payload):
    """True if every number in the AI text also appears in the data we sent."""
    allowed = _numbers(json.dumps(source_payload)) | {1.0, 2.0, 3.0}
    allowed |= {float(round(x)) for x in allowed}
    return _numbers(output_text) <= allowed


def categorise_missing(client, model, df):
    """Fill blank categories. Only unique descriptions are sent, nothing else."""
    df = df.copy()
    blank = df["category"] == ""
    if not blank.any():
        return df, [], 0

    todo = df.loc[blank, "description"].unique().tolist()
    system_prompt = load_prompt("categorise.txt")
    mapping, notes, fallback = {}, [], 0

    for start in range(0, len(todo), BATCH_SIZE):
        batch = todo[start:start + BATCH_SIZE]
        payload = {"items": [{"id": i, "description": d} for i, d in enumerate(batch)]}
        try:
            data = call_json(client, model, system_prompt, payload)
            results = data.get("results", [])
            got = {}
            for r in results if isinstance(results, list) else []:
                if isinstance(r, dict) and r.get("category") in CATEGORIES:
                    got[r.get("id")] = r["category"]
        except AIError as exc:
            if str(exc).startswith("Groq API error"):
                raise  # API is down / key is wrong - stop and tell the user
            got = {}
            notes.append(f"A batch of {len(batch)} descriptions could not be categorised: {exc}")
        for i, desc in enumerate(batch):
            if i in got:
                mapping[desc] = (got[i], "AI")
            else:
                mapping[desc] = ("Other", "AI-fallback")
                fallback += 1

    for idx in df.index[blank]:
        cat, src = mapping[df.at[idx, "description"]]
        df.at[idx, "category"] = cat
        df.at[idx, "category_source"] = src
    return df, notes, fallback


def get_saving_opportunities(client, model, cat_table):
    """Ask Groq for three distinct category tips and validate every field."""
    valid_names = set(cat_table["category"].astype(str))
    if len(valid_names) < 3:
        names = ", ".join(sorted(valid_names)) or "none"
        raise AIError(
            "At least 3 categories with positive spending are needed to create "
            "3 different saving opportunities. Found "
            f"{len(valid_names)} ({names}). Add expense rows in more categories "
            "or check whether refunds/zero amounts removed categories."
        )

    payload = {"category_totals": [
        {"category": r.category, "total_inr": round(float(r.amount), 2),
         "share_percent": float(r.share_pct)}
        for r in cat_table.itertuples()
    ]}
    system_prompt = load_prompt("savings_opportunities.txt")
    last_problem = "The response did not match the required format."

    # Retry a few times because structured JSON output can still omit or repeat fields.
    for attempt in range(3):
        try:
            data = call_json(client, model, system_prompt, payload)
        except AIError as exc:
            if str(exc).startswith("Groq API error"):
                raise
            last_problem = str(exc)
            continue
        items = data.get("opportunities")
        if not isinstance(items, list) or len(items) != 3:
            last_problem = "AI did not return exactly 3 opportunities."
            continue

        cleaned = []
        invalid_item = False
        for item in items:
            if not isinstance(item, dict):
                last_problem = "An opportunity was not a JSON object."
                invalid_item = True
                break
            category = item.get("category")
            tip = item.get("tip")
            if category not in valid_names:
                last_problem = f"AI returned a category not present in your data: {category!r}."
                invalid_item = True
                break
            if not isinstance(tip, str) or not tip.strip():
                last_problem = f"The tip for {category!r} was empty."
                invalid_item = True
                break
            cleaned.append({"category": category, "tip": tip.strip()})

        if invalid_item:
            continue
        if len({item["category"] for item in cleaned}) != 3:
            last_problem = "AI repeated a category instead of selecting 3 different categories."
            continue
        if not numbers_grounded(" ".join(item["tip"] for item in cleaned), payload):
            last_problem = "AI included a number that was not present in the expense data."
            continue
        return cleaned

    # A malformed model response should not make the whole dashboard unusable.
    # Use transparent, category-based fallback wording; all amounts still come
    # from pandas and no AI-generated numbers are introduced.
    fallback_tips = {
        "Food": "Plan meals ahead and compare home-cooked options with food delivery.",
        "Travel": "Combine nearby errands and compare practical travel options.",
        "Bills": "Review recurring services and check whether any plan is unused.",
        "Shopping": "Pause before non-essential purchases and compare alternatives.",
        "Health": "Review recurring wellness expenses while keeping necessary care a priority.",
        "Other": "Review miscellaneous purchases and separate essential from optional spending.",
    }
    chosen = cat_table.sort_values("amount", ascending=False)["category"].astype(str).tolist()[:3]
    return [
        {"category": category, "tip": fallback_tips.get(category, fallback_tips["Other"])}
        for category in chosen
    ]


def get_summary(client, model, facts):
    system_prompt = load_prompt("budget_summary.txt")
    text = ""
    for _ in range(2):
        try:
            data = call_json(client, model, system_prompt, facts)
        except AIError as exc:
            if str(exc).startswith("Groq API error"):
                raise
            break
        text = data.get("summary", "") if isinstance(data.get("summary", ""), str) else ""
        text = text.strip()
        if text and len(text.split()) <= MAX_SUMMARY_WORDS and numbers_grounded(text, facts):
            return text
    if text and numbers_grounded(text, facts):  # only too long: trim in Python
        return " ".join(text.split()[:MAX_SUMMARY_WORDS]) + "..."
    # Keep the dashboard available if the model returns malformed or
    # unsupported text. These values are already calculated by the app.
    status = str(facts.get("status", "within budget"))
    difference = float(facts.get("difference_inr", 0))
    amount_text = inr(difference)
    top_categories = facts.get("top_categories", [])
    top_name = (
        str(top_categories[0].get("category", "your main category"))
        if top_categories and isinstance(top_categories[0], dict)
        else "your main category"
    )
    if status == "over budget":
        return (
            f"You are over your monthly budget by {amount_text}. "
            f"Your highest spending category is {top_name}. "
            "Review optional purchases and recurring expenses before your next budget period. "
            "Small, consistent changes can make your budget easier to manage."
        )
    return (
        f"You are within your monthly budget, with {amount_text} remaining. "
        f"Your highest spending category is {top_name}. "
        "Keep reviewing optional purchases and recurring expenses. "
        "Consistent tracking can help you stay on course."
    )


# --------------------------------------------------------------------------
# Numbers: pandas only
# --------------------------------------------------------------------------
def category_totals(df):
    cat = df.groupby("category", as_index=False)["amount"].sum()
    cat = cat[cat["amount"] > 0].sort_values("amount", ascending=False).reset_index(drop=True)
    total = float(df["amount"].sum())
    cat["share_pct"] = (cat["amount"] / total * 100).round(1) if total > 0 else 0.0
    return cat


def inr(x):
    return f"₹{x:,.2f}"


# --------------------------------------------------------------------------
# Streamlit UI
# --------------------------------------------------------------------------
st.set_page_config(page_title="Personal Expense Budget Advisor", page_icon="💰", layout="wide")
st.title("💰 Personal Expense Budget Advisor")
st.caption("General budgeting suggestions only - not financial advice. "
           "Upload synthetic or non-confidential data. UPI IDs and long account-like numbers are masked automatically.")

with st.sidebar:
    st.header("Inputs")
    uploaded = st.file_uploader("Upload monthly_expenses.csv", type=["csv"])
    use_sample = st.checkbox("Use the sample CSV", value=False, disabled=uploaded is not None)
    budget = st.number_input("Monthly budget (INR)", min_value=0.0, value=50000.0, step=500.0)
    model = get_setting("GROQ_MODEL", DEFAULT_MODEL)
    st.caption(f"Model: `{model}`")
    st.caption("Required columns: " + ", ".join(REQUIRED_COLUMNS))

if uploaded is not None:
    raw, read_err = read_csv(uploaded)
    source_key = f"upload:{uploaded.name}:{uploaded.size}"
elif use_sample:
    raw, read_err = read_csv(SAMPLE_CSV)
    source_key = "sample"
else:
    st.info("Upload a CSV or tick **Use the sample CSV** in the sidebar to begin.")
    st.stop()

if read_err:
    st.error(read_err)
    st.stop()

st.subheader("1. Data preview")
st.dataframe(raw)

clean, errors, warns = validate_and_clean(raw)
if errors:
    st.error("Please fix the file and upload it again:")
    for e in errors:
        st.write(f"- {e}")
    st.stop()
for w in warns:
    st.warning(w)

n_blank = int((clean["category"] == "").sum())
n_refunds = int((clean["amount"] < 0).sum())
st.success(f"File is valid: {len(clean)} expenses, {n_blank} without a category, {n_refunds} refund(s).")

if st.button("Analyse my expenses", type="primary"):
    api_key = get_setting("GROQ_API_KEY")
    if not api_key:
        st.error("GROQ_API_KEY is not set. Add it to .env (local) or Streamlit Secrets (cloud).")
        st.stop()
    try:
        client = get_client(api_key)
        with st.spinner("Categorising expenses..."):
            categorised, notes, fallback = categorise_missing(client, model, clean)
        cat_table = category_totals(categorised)
        if cat_table.empty:
            raise AIError("There is no positive spending to analyse (all amounts are zero or refunds).")
        total = float(categorised["amount"].sum())
        with st.spinner("Finding saving opportunities..."):
            tips = get_saving_opportunities(client, model, cat_table)
        diff = budget - total
        facts = {
            "total_spend_inr": round(total, 2),
            "monthly_budget_inr": round(budget, 2),
            "difference_inr": round(abs(diff), 2),
            "status": "over budget" if diff < 0 else "within budget",
            "top_categories": [{"category": r.category, "total_inr": round(float(r.amount), 2)}
                               for r in cat_table.head(3).itertuples()],
            "saving_tips": tips,
        }
        with st.spinner("Writing your summary..."):
            summary = get_summary(client, model, facts)
        st.session_state["result"] = {
            "key": source_key, "budget": budget, "df": categorised, "notes": notes,
            "fallback": fallback, "tips": tips, "summary": summary,
        }
    except AIError as exc:
        st.session_state.pop("result", None)
        st.error(str(exc))
        st.stop()

res = st.session_state.get("result")
if not res or res["key"] != source_key:
    st.stop()

df = res["df"]
cat_table = category_totals(df)
total = float(df["amount"].sum())
gap = budget - total  # pandas/python arithmetic, never the LLM

# Global dashboard search: transactions, categories, payment modes,
# budget summary, and AI-generated saving opportunities.
st.subheader("Search the entire dashboard")
global_query = st.text_input(
    "Search expenses, descriptions, categories, payment modes, or insights",
    placeholder="Try: food, UPI, shopping, travel, budget...",
    key="global_dashboard_search",
).strip()

if global_query:
    query_mask = df.astype(str).apply(
        lambda column: column.str.contains(
            global_query, case=False, na=False, regex=False
        )
    ).any(axis=1)
    matching_expenses = df.loc[query_mask].copy()

    matching_categories = cat_table[
        cat_table["category"].astype(str).str.contains(
            global_query, case=False, na=False, regex=False
        )
    ]
    matching_tips = [
        tip for tip in res["tips"]
        if global_query.casefold() in (
            str(tip.get("category", "")) + " " + str(tip.get("tip", ""))
        ).casefold()
    ]
    summary_matches = global_query.casefold() in str(res["summary"]).casefold()
    budget_matches = any(
        global_query.casefold() in value.casefold()
        for value in [
            "budget", "total spend", "remaining", "over budget",
            "within budget", "monthly budget"
        ]
    )

    st.caption(
        f"Found {len(matching_expenses)} matching transaction(s), "
        f"{len(matching_categories)} matching categor(ies), and "
        f"{len(matching_tips)} matching saving tip(s)."
    )
    if not matching_expenses.empty:
        st.markdown("**Matching transactions**")
        st.dataframe(matching_expenses, use_container_width=True)
    if not matching_categories.empty:
        st.markdown("**Matching categories**")
        st.dataframe(matching_categories, use_container_width=True)
    if matching_tips:
        st.markdown("**Matching saving opportunities**")
        for tip in matching_tips:
            st.write(f"**{tip['category']}:** {tip['tip']}")
    if summary_matches:
        st.markdown("**Matching budget summary**")
        st.write(res["summary"])
    if budget_matches:
        st.markdown("**Budget figures**")
        st.write({
            "Total spend (INR)": round(total, 2),
            "Monthly budget (INR)": round(float(budget), 2),
            "Remaining / over budget (INR)": round(abs(gap), 2),
            "Status": "Over budget" if gap < 0 else "Within budget",
        })
    if (matching_expenses.empty and matching_categories.empty
            and not matching_tips and not summary_matches and not budget_matches):
        st.info("No matching dashboard content found. Try another keyword.")
else:
    st.caption("Search across your transactions and dashboard insights. Leave empty to show the full dashboard.")

st.subheader("2. Budget check")
c1, c2, c3 = st.columns(3)
c1.metric("Total spend", inr(total))
c2.metric("Monthly budget", inr(budget))
c3.metric("Remaining" if gap >= 0 else "Over budget by", inr(abs(gap)))
if gap < 0:
    st.error(f"⚠️ Over budget: you spent {inr(abs(gap))} more than your budget of {inr(budget)}.")
else:
    st.success(f"✅ Within budget with {inr(gap)} to spare.")
if res["budget"] != budget:
    st.info("The budget changed after the AI advice was written. Click **Analyse my expenses** to refresh the advice.")

st.subheader("3. Where the money went")
left, right = st.columns([3, 2])
with left:
    pie = alt.Chart(cat_table).mark_arc(innerRadius=60).encode(
        theta=alt.Theta("amount:Q"),
        color=alt.Color("category:N", sort=list(cat_table["category"])),
        tooltip=["category:N", alt.Tooltip("amount:Q", format=",.2f"), "share_pct:Q"],
    ).properties(height=360)
    st.altair_chart(pie)
with right:
    st.dataframe(cat_table.rename(columns={"amount": "total (INR)", "share_pct": "share %"}))
    if n_refunds:
        st.caption(f"{n_refunds} refund(s) are netted off their category. Categories with zero or negative net spend are not shown.")

st.subheader("4. Top 3 saving opportunities")
for i, t in enumerate(res["tips"], 1):
    st.markdown(f"**{i}. {t['category']}** - {t['tip']}")

st.subheader("5. Budget summary")
st.write(res["summary"])
st.caption("AI-generated, general guidance only - not financial advice.")

ai_rows = int(df["category_source"].isin(["AI", "AI-fallback"]).sum())
st.caption(f"Categories filled by AI: {ai_rows} row(s). Uncertain/failed: {res['fallback']} row(s) set to 'Other'.")
for n in res["notes"]:
    st.warning(n)

st.subheader("6. Download")
out = df.copy()
out["date"] = out["date"].dt.strftime("%Y-%m-%d")
st.download_button("Download categorised expenses (CSV)", out.to_csv(index=False).encode("utf-8"),
                   file_name="categorised_expenses.csv", mime="text/csv")
