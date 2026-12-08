# Expense Advisor - updated project package

## Run on Windows
1. Extract this ZIP file.
2. Open the `expense_advisor` folder in VS Code.
3. Open Terminal in that folder.
4. Run `py -m venv .venv`
5. Run `.venv\Scripts\activate`
6. Run `pip install -r requirements.txt`
7. Copy `.env.example` to `.env` and add your Groq API key.
8. Run `streamlit run app.py`
9. In the sidebar, choose **Use the sample CSV**, then click **Analyse my expenses**.

You can also double-click `run_windows.bat` after completing steps 4-7.

## Fix included
The saving-opportunity validator now reports the exact reason a response was rejected.
It also checks whether the uploaded data has at least three categories with positive
spending. Three distinct suggestions cannot be generated from fewer than three such
categories under the project's distinct-category rule.

The revised prompt asks Groq for exactly three distinct category tips and tells it not
to invent categories or include unsupported numbers. The Python application still
validates the result; AI-generated amounts are never used for calculations.

## If it still fails
- Confirm `GROQ_API_KEY` is valid and has API access.
- Check the error shown in the Streamlit page; it now includes the last validation issue.
- Ensure your CSV has at least three categories with positive net spending.
- Keep the required columns: `date, description, amount, payment_mode, category`.
- Do not upload real confidential financial data.
\n\n## Global dashboard search\n\nThe dashboard includes a global search box for transactions, descriptions, categories, payment modes, budget summary text, and AI saving opportunities. Search is case-insensitive and supports partial text matches. Clear the search box to return to the full dashboard.\n