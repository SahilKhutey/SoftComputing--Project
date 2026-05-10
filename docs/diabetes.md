# Diabetes Risk Predictor Logic

## Overview
This module uses a Fuzzy Inference System (FIS) to assess the risk of diabetes based on two primary medical metrics: **BMI** and **Glucose levels**.

## Fuzzy Inference System (FIS)

### Input Variables
1.  **BMI (Body Mass Index)**
    - Range: 15 to 45
    - Categories: Low, Normal, High, Very High
2.  **Glucose Levels (mg/dL)**
    - Range: 70 to 200
    - Categories: Normal, Prediabetic, Diabetic

### Output Variable
- **Diabetes Risk (%)**
  - Range: 0 to 100
  - Categories: Low, Medium, High, Very High

### Rule Base
- IF Glucose is Diabetic THEN Risk is Very High.
- IF BMI is Normal AND Glucose is Normal THEN Risk is Low.
- IF BMI is High AND Glucose is Prediabetic THEN Risk is High.
- ... (and more)

## Implementation
The logic is encapsulated in the `DiabetesFuzzyEngine` class within `modules/diabetes/routes.py`. It uses the `skfuzzy` library for computation.
