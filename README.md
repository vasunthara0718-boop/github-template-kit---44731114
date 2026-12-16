# github-template-kit---44731114

**Name:** Vasunthara Devi  
**Course:** T.I.M.E. Generative AI Module  
**Mini Project:** Personal Expense Budget Advisor (AI-07)

## About Me

I am Vasunthara Devi, a student interested in Python programming, Artificial Intelligence, Data Science and Generative AI.

Through the T.I.M.E. Generative AI Module, I learned how to use AI tools for programming, problem-solving, prompt engineering and application development.

## Skills I Learned

- Python Programming
- Generative AI and Large Language Models (LLMs)
- Prompt Engineering
- Streamlit Application Development
- Data Analysis using Pandas
- Data Visualization using Altair
- Groq API Integration
- AI-assisted Application Development
- CSV Data Processing
- Git and GitHub

## My Work

| Day | Folder | What is Inside |
|---|---|---|
| 1 | day1 | Hallucination log and AI tool comparison |
| 2 | 1-prompt-templates | Five best prompts, before-and-after versions and results |
| 3–4 | 2-ai-coding | AI-generated code, bug identification and fixes |
| 4 | 3-productivity | AI-generated summary, email and slide outline |
| 5 | 4-ai-mini-project | Personal Expense Budget Advisor project |
| 5 | 5-reflection.md | What AI did well, where it failed and what I learned |

## Mini Project: Personal Expense Budget Advisor

### Project Description

Personal Expense Budget Advisor is a Python-based web application developed using Streamlit and Generative AI.

The application helps users analyse their monthly expenses, categorise transactions, compare spending with a monthly budget and receive AI-generated suggestions to save money.

It uses Pandas for accurate financial calculations and the Groq API for AI-powered expense categorisation and budgeting suggestions.

### Objectives

- Analyse monthly personal expense data.
- Categorise expenses automatically using AI.
- Calculate total spending for each category.
- Compare total expenses with the monthly budget.
- Identify possible saving opportunities.
- Generate a short and friendly budget summary.
- Provide a downloadable categorised expense report.

### Technologies Used

- Python
- Streamlit
- Pandas
- Groq API
- Llama 3.3 70B Versatile
- Altair
- Python-dotenv
- CSV

### Features

**CSV Upload:** Upload monthly expense data through the Streamlit application.

**Data Validation:** Check required columns, dates, amounts and payment modes.

**AI Expense Categorisation:** Automatically categorise blank expense categories into Food, Travel, Bills, Shopping, Health and Other.

**Budget Analysis:** Compare total expenses with the monthly budget.

**Expense Dashboard:** Display category-wise spending and visualise expenses using a pie chart.

**Saving Opportunities:** Generate three AI-based suggestions to help reduce unnecessary spending.

**Budget Summary:** Generate a short AI-powered summary of monthly spending.

**Download Report:** Download the categorised expense data as a CSV file.

**Privacy Protection:** Mask UPI IDs and account-like numbers before displaying or sharing data.

### Project Workflow

1. Upload the monthly expense CSV file.
2. Validate and preview the uploaded data.
3. Categorise blank expense categories using the Groq API.
4. Calculate category totals and total spending using Pandas.
5. Compare expenses with the monthly budget.
6. Generate saving opportunities and a budget summary using AI.
7. Display the results through the Streamlit dashboard.
8. Download the categorised expense report.

### Project Components

| Component | Description |
|---|---|
| Python | Application logic and validation |
| Streamlit | Web application interface |
| Pandas | Data processing and calculations |
| Groq API | AI-powered expense categorisation and suggestions |
| Llama 3.3 70B Versatile | Language model |
| Altair | Pie chart visualization |
| Python-dotenv | Secure API key configuration |

### How to Run the Project

**Step 1: Install the required libraries**

```bash
pip install -r requirements.txt
```

**Step 2: Configure your Groq API key**

Create a `.env` file and add:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

**Step 3: Run the application**

```bash
streamlit run app.py
```

**Step 4: Upload the CSV file**

Upload your monthly expense CSV file through the Streamlit application.

**Step 5: Analyse expenses**

Enter your monthly budget and view expense categories, charts, saving suggestions and the budget summary.

### Expected CSV Columns

- date
- description
- amount
- payment_mode
- category

### Future Enhancements

- Add monthly and yearly expense comparisons.
- Introduce expense prediction using historical data.
- Add interactive financial analytics.
- Provide PDF and Excel report downloads.
- Add more personalised budgeting recommendations.
- Develop a mobile-friendly interface.

### Responsible AI Usage

- Keep API keys secure.
- Protect personal financial information.
- Use Pandas for financial calculations.
- Validate AI-generated responses.
- Use synthetic or non-confidential data for testing.
- Treat AI suggestions as general budgeting guidance.
- Maintain human involvement in financial decisions.

### Learning Outcome

Through this mini-project, I learned how to integrate Generative AI with Python applications, process CSV datasets using Pandas, develop interactive dashboards using Streamlit and generate AI-powered budgeting suggestions through the Groq API.

This project helped me understand the importance of prompt engineering, data validation, responsible AI usage and the practical applications of Generative AI in personal expense management.
