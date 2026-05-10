# Online Exam Difficulty Adjuster Logic

## Overview
Dynamically adjusts the difficulty of an online examination based on the student's current score and the time taken to answer.

## Fuzzy Inference System (FIS)

### Input Variables
1.  **Student Score (%)**
    - Range: 0 to 100
    - Categories: Low, Medium, High
2.  **Time Taken (Minutes)**
    - Range: 0 to 60
    - Categories: Fast, Moderate, Slow

### Output Variable
- **Next Question Difficulty (Scale 0-10)**
  - Range: 0 to 10
  - Categories: Easy, Medium, Hard

### Rule Base Highlights
- IF Score is High AND Time is Fast THEN Difficulty is Hard.
- IF Score is Low AND Time is Slow THEN Difficulty is Easy.
- IF Score is High AND Time is Slow THEN Difficulty is Medium.

## Implementation
Located in `modules/online_exam/routes.py` using the `OnlineExamFuzzyEngine` class.
