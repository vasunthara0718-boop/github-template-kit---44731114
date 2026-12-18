# 2. AI Coding – Bug Identification and Fix

## Task
Use AI to identify and fix a bug in a Python program.

## 1. Original Code (Before Fix)

```python
# Program to calculate the average of numbers

numbers = [10, 20, 30, 40, 50]

total = sum(numbers)

average = total / (len(numbers) - 1)

print("Average:", average)
```

## 2. Bug Identified

**Bug:** The program uses `len(numbers) - 1` instead of `len(numbers)`.

**Problem:** The average is calculated incorrectly because the program divides the total by the wrong count.

**Expected Output:**
```text
Average: 30.0
```

**Actual Output:**
```text
Average: 37.5
```

## 3. AI Prompt Used

```text
ROLE: You are an experienced Python developer.

TASK: Find and fix the bug in the given Python program.

INSTRUCTIONS:
1. Identify the incorrect line.
2. Explain why it causes an error.
3. Provide the corrected code.
4. Show the expected output.
5. Explain the correction in simple English.

CODE:
numbers = [10, 20, 30, 40, 50]
total = sum(numbers)
average = total / (len(numbers) - 1)
print("Average:", average)
```

## 4. Corrected Code (After Fix)

```python
# Program to calculate the average of numbers

numbers = [10, 20, 30, 40, 50]

total = sum(numbers)

average = total / len(numbers)

print("Average:", average)
```

## 5. Output After Fix

```text
Average: 30.0
```

## 6. Change Made

- Replaced `len(numbers) - 1` with `len(numbers)`.
- Corrected the average calculation.
- Tested the program with the given five numbers.
- Verified that the output is correct.

## 7. Result After Fix

**Improved – Bug successfully fixed.**

## 8. Tools Used

- AI Tool: ChatGPT
- Programming Language: Python
- Editor: Visual Studio Code
- Concept: Debugging and Basic Arithmetic

## 9. Honest Conclusion

AI helped identify the logical error in the average calculation and suggested the correct solution. By understanding the error and testing the corrected program, I learned how AI can support debugging and improve programming skills.