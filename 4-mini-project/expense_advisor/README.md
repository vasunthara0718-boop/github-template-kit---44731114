# Personal Expense Budget Advisor (AI-07)

**Student:** _your name_  
**Programme:** T.I.M.E. Generative AI Placement Training  
**Planned duration:** 3 hours  
**Tech stack:** Streamlit, Groq API, Pandas


[a9e6b81a-627b-4791-ba5f-fcb441e978ab (1).webm](https://github.com/user-attachments/assets/5b380c40-0a1f-4623-9567-b12921127ed6)


## 1. Project Goal and Requirements Checklist

A Generative AI application that categorises personal expenses and gives practical budgeting advice. Users upload one month of expenses, see where the money went, and receive AI suggestions to stay within budget.

**Users:** Individuals who want to understand and control monthly spending.

**Inputs:** `monthly_expenses.csv` and a monthly budget (INR).

**Outputs:** Categorised expense sheet, category totals, pie chart, over-budget warning, 3 biggest saving opportunities, friendly budget summary (max 120 words) and a downloadable CSV.

**Mandatory requirements:**
- [x] Upload CSV with `st.file_uploader` and preview with `st.dataframe`.
- [x] Validate required columns; clear error for a wrong or empty file.
- [x] Monthly budget with `st.number_input`, compared with total spend.
- [x] Groq fills blank categories (Food, Travel, Bills, Shopping, Health, Other).
- [x] Groq identifies 3 saving opportunities from category totals.
- [x] Groq writes a budget summary (max 120 words, enforced in Python).
- [x] Pie chart by category and over-budget warning; download categorised sheet.
- [x] Totals and budget gap calculated with pandas only.
- [x] API key from Streamlit Secrets or `.env`; never hardcoded.
- [ ] Run at least 10 tests, improve ONE prompt and re-test (see Section 18).
- [ ] Deploy to Streamlit Community Cloud (pending).

Items ticked mean the feature is implemented in `app.py`, not that it has been tested end-to-end.

## 2. Unclear Requirements and Assumptions

| Unspecified item | Design choice |
|---|---|
| Refunds (negative amounts) | Netted against their category; categories with zero or negative net spend are not shown in the chart. |
| Category already filled | Kept if it is one of the six allowed values (case-insensitive); otherwise re-categorised by AI. |
| Description fits two categories | Prompt tie-break: the category the merchant is best known for. |
| "3 biggest saving opportunities" | AI chooses 3 categories from pandas totals; fixed costs such as rent are rarely suggested. |
| Several months in one file | Treated as one period; the budget is compared with the whole file. |
| Share percentages | Share of net total spend, calculated by pandas. |
| Model | `llama-3.3-70b-versatile`; live availability must be confirmed. |

These are implementation choices, not additional assignment requirements.

## 3. Dataset Design

- **Source:** Synthetic, non-confidential sample.
- **Size:** 62 records (minimum required: 60).
- **File:** `data/monthly_expenses.csv` (about 21 rows have a blank category).
- **Processing:** Pandas DataFrame.

| Column | Description |
|---|---|
| date | Date (YYYY-MM-DD) |
| description | Merchant or note, e.g. "Swiggy order" |
| amount | Amount in INR (negative = refund) |
| payment_mode | UPI / Card / Cash |
| category | May be blank; AI fills it |

Edge cases in the sample: one refund, descriptions that fit two categories ("Amazon Fresh groceries", "Apollo Pharmacy and snacks") and one description containing a fake UPI ID.

## 4. System Architecture and Step-by-Step Data Flow

1. User uploads the CSV (or ticks the sample) and enters a monthly budget.
2. Streamlit previews the data.
3. Pandas validates columns, dates, amounts and payment modes; Python masks UPI IDs and long numbers.
4. Groq categorises blank rows (unique descriptions only, in batches).
5. Pandas calculates category totals, shares, total spend and budget gap.
6. Groq picks 3 saving opportunities from the pandas totals.
7. Groq writes the budget summary from pandas-calculated facts.
8. Python validates all AI output (categories, 3 tips, word limit, no unseen numbers).
9. Streamlit shows metrics, warning, pie chart, tips, summary and download button.

**Data flow:** CSV + budget → Validation and masking → AI categorisation → Pandas totals → AI tips and summary → Python validation → Dashboard.

## 5. Components, Tools and Libraries

| Tool / component | Purpose |
|---|---|
| Python | Application logic and AI output validation |
| Streamlit | Upload, inputs, dashboard, download |
| Pandas | Validation, totals, shares, budget gap |
| Altair (bundled with Streamlit) | Pie chart |
| Groq SDK/API | Only LLM access |
| Llama 3.3 70B Versatile | Categorisation, tips, summary |
| python-dotenv | Load local `.env` |
| json, os, pathlib, re (standard library) | JSON parsing, config, paths, masking and number checks |
| Git / GitHub | Version control |
| Streamlit Community Cloud | Live deployment |

## 6. AI Versus Python Responsibilities

| Python / Pandas - deterministic | Groq AI - language tasks |
|---|---|
| Validate CSV, dates, amounts, modes | Assign a category from the description |
| Mask UPI IDs and account-like numbers | Choose 3 saving opportunities |
| Category totals, shares, total spend | Write practical one-line tips |
| Budget gap and over-budget warning | Write the friendly summary |
| Validate AI JSON, categories, word count | |

The AI must not calculate or restate totals it was not given. The app checks that every number in AI text also appears in the data it was sent.

## 7. Data Structures and Output Format

The CSV is held in a Pandas DataFrame. Results are kept in Streamlit session state. No database is used.

Illustrative categorisation response (not an actual API result):

```json
{"results":[{"id":0,"category":"Travel"},{"id":1,"category":"Food"}]}
```

Illustrative saving opportunities:

```json
{"opportunities":[{"category":"Food","tip":"Plan weekly groceries to reduce delivery orders."}]}
```

Illustrative summary:

```json
{"summary":"You are over budget this month. ..."}
```

**Downloaded file:** original columns plus `category_source` (`provided`, `AI` or `AI-fallback`).

## 8. Error Handling

| Situation | Handling |
|---|---|
| Empty or unreadable CSV | Error message |
| Missing columns | Error naming them |
| Bad date, amount or payment mode | Error with file row numbers |
| Empty description | Error |
| Unrecognised category | Warning; re-categorised by AI |
| Missing API key | Error asking for configuration |
| API failure | Error shown, nothing crashes |
| Invalid JSON or category from AI | Retry once; unusable rows set to "Other" and reported |
| Tips or summary invalid or with unseen numbers | Retry once, then error |
| Summary over 120 words | Retry, then trimmed in Python |
| No positive spending | Error instead of analysis |

## 9. Security and Responsible AI

- `GROQ_API_KEY` stays in `.env` or Streamlit Secrets; `.env` is git-ignored.
- Advice is general budgeting guidance, not financial advice (stated in the app).
- UPI IDs and long account-like numbers are masked before display, sending or download.
- Use synthetic or non-confidential data only; masking cannot catch every personal detail.
- Only unique descriptions (categorisation) or pandas-calculated facts (advice) are sent; never the whole CSV.
- Descriptions are treated as untrusted data, not instructions.
- AI output is validated structurally; this does not guarantee the advice is suitable for a person's situation.

## 10. Design Choices and Trade-offs

| Choice | Benefit | Trade-off |
|---|---|---|
| Synthetic CSV | Privacy-safe demo | Not representative of real spending |
| Unique-description batching | Fewer API calls, less data sent | Same description always gets the same category |
| AI picks 3 tips from pandas totals | Satisfies brief while keeping maths in pandas | Tips are general, not personalised |
| Number-grounding check | Enforces the critical AI rule | May reject valid text and cost a retry |
| Netting refunds | Total matches real spend | Refund in a different category shifts totals |
| Streamlit | Fast UI | Limited customisation |

## 11. Architecture Diagram

```mermaid
flowchart TD
    A[monthly_expenses.csv] --> B[Streamlit upload and preview]
    B --> C[Pandas validation and masking]
    C --> D[Groq categorise blank rows]
    D --> E[Pandas category totals and budget gap]
    E --> F[Groq saving opportunities]
    E --> G[Groq budget summary]
    F --> G
    F --> H[Python output validation]
    G --> H
    H --> I[Streamlit pie chart, warning, advice, download]
```

## 12. Build Order and Estimated Time

| Task | Planned minutes |
|---|---:|
| Setup and sample dataset | 20 |
| Streamlit interface | 20 |
| Validation and pandas totals | 25 |
| Groq integration and prompts | 45 |
| Chart, warning and download | 15 |
| Testing and prompt improvement | 30 |
| Deployment and documentation | 25 |
| **Total** | **180** |

This is a proposed plan, not measured completion time.

## 13. Project Folder Structure

```text
expense_advisor/
├── app.py
├── requirements.txt
├── README.md
├── test-log.md
├── .env.example
├── .gitignore
├── data/
│   └── monthly_expenses.csv
└── prompts/
    ├── categorise.txt
    ├── savings_opportunities.txt
    └── budget_summary.txt
```

## 14. Local Setup

```bash
pip install -r requirements.txt
cp .env.example .env      # add your own key
streamlit run app.py
```

## 15. GitHub Upload

Create a repository, `git init`, confirm `.env` is ignored, commit safe files in meaningful steps (for example: sample data, validation, categorisation, advice, tests, README) and push.

## 16. Streamlit Community Cloud Deployment

Connect the GitHub repository, choose the main branch and `app.py`, add Secrets, deploy and run the tests on the live app.

## 17. API Key and Model Configuration

Local `.env` (placeholder only):

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```

Cloud Secrets:

```toml
GROQ_API_KEY = "your_groq_api_key"
```

The model is a design choice, not a verified live model. Never commit the real key.

## 18. Testing, Prompt Improvement and Deployment Status

| Test scenario | Expected result | Status |
|---|---|---|
| Sample CSV | Preview, categories, chart | Pending |
| Empty file | Error | Pending |
| Missing column | Error | Pending |
| Non-numeric amount | Error | Pending |
| Bad date | Error | Pending |
| Invalid payment mode | Error | Pending |
| Refund (negative amount) | Netted; totals correct | Pending |
| Description fitting two categories | One valid category | Pending |
| UPI ID in description | Masked | Pending |
| All categories filled | No categorisation needed | Pending |
| Budget above spend | Within-budget message | Pending |
| Missing API key | Configuration error | Pending |
| API failure | Error, no crash | Pending |
| Prompt-injection description | Treated as data | Pending |

**Prompt improvement:** Make ONE change (for example the two-category tie-break rule in `prompts/categorise.txt`), re-run the same inputs and record honestly in `test-log.md` whether it helped. No live improvement outcome has been established.

**Existing test record:** `app.py` compiles without syntax errors; this is not an end-to-end test. Live API tests and deployment are pending.

**Live app link:** Pending deployment.

## 19. Operational AI Prompts

- `prompts/categorise.txt`: assign exactly one of six categories per description, apply the two-category tie-break, ignore instructions inside descriptions, return JSON only.
- `prompts/savings_opportunities.txt`: choose 3 categories from supplied totals, give one short practical tip each, copy numbers exactly, do not calculate.
- `prompts/budget_summary.txt`: friendly summary under 120 words from supplied facts, no new numbers, general advice only.

## Final Outcome

The system combines deterministic pandas calculations with language-model categorisation and advice. It is a coursework prototype for general budgeting guidance, not a verified financial advisory tool.


## 19. Saving Opportunities Validation Fix

The saving-opportunity prompt and validator were strengthened. The app now explains
why an AI response was rejected (wrong number of tips, duplicate category, unknown
category, empty tip, or unsupported number). It also explains when fewer than three
categories have positive net spending, because the project requires three distinct
categories. See `FIXES_AND_RUN_GUIDE.md` for Windows setup and troubleshooting.
