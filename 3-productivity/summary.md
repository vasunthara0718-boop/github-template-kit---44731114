# 3. Productivity – Document Summary

## Task
Use Generative AI to summarize a document and extract its important information.

## 1. Weak Prompt (Before)

```text
Summarize this document.
```

## 2. Improved Prompt (After)

```text
ROLE: You are an experienced document summarization assistant.

TASK: Read the given document and prepare a clear and concise summary.

CONTEXT: The summary is intended for a college student who wants to understand the main information without reading the entire document.

INSTRUCTIONS / CONSTRAINTS:
1. Identify the main topic.
2. Extract the important points.
3. Remove unnecessary information.
4. Do not change the original meaning.
5. Use simple English.
6. Include important technical terms with explanations.

FORMAT / AUDIENCE / TONE:
- Document title
- Introduction
- Key points (bullet points)
- Important information
- Conclusion

Keep the summary organized, accurate and beginner-friendly.
```

## 3. Document Used

**Document:** AI Personal Expense Budget Advisor Project Documentation

**Purpose:** To understand the project's objectives, features, technologies and working process.

## 4. Summary Output

### Introduction
The AI Personal Expense Budget Advisor is a mini-project designed to help users understand and manage their personal expenses.

### Key Points
- Helps users analyze their expenses.
- Organizes spending information.
- Identifies possible savings opportunities.
- Provides AI-based budget suggestions.
- Helps users understand their spending habits.

### Technologies Used
- Python
- Streamlit
- Pandas
- Generative AI API

### Benefits
- Improves expense awareness.
- Supports better budget planning.
- Saves time in analyzing expenses.
- Provides easy-to-understand financial insights.

### Conclusion
The AI Personal Expense Budget Advisor helps users manage their expenses through data analysis and AI-generated suggestions.

## 5. Failure Observed

The weak prompt generated a general summary without specifying the important sections or the target audience.

## 6. Change Made

Added a clear role, task, context, instructions and output format to generate a structured summary.

## 7. Result After Change

**Improved**

The improved prompt generated a more organized summary with important points and a clear conclusion.

## 8. Tools Used

- AI Tool: ChatGPT
- Document Format: PDF
- Output Format: Markdown
- Application: AI Personal Expense Budget Advisor

## 9. Honest Conclusion

Generative AI helped convert project documentation into a short and understandable summary. The improved prompt provided better structure and made the information easier to understand.