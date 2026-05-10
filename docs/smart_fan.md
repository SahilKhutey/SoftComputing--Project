# Smart Fan Speed Controller Logic

## Overview
This module automates fan speed adjustment based on ambient conditions to optimize both comfort and energy efficiency.

## Fuzzy Inference System (FIS)

### Input Variables
1.  **Temperature (°C)**
    - Range: 0 to 40
    - Categories: Cold, Moderate, Hot
2.  **Comfort Level (Scale 1-10)**
    - Range: 1 to 10
    - Categories: Low, Medium, High

### Output Variable
- **Fan Speed (%)**
  - Range: 0 to 100
  - Categories: Slow, Medium, Fast

### Membership Functions
- **Temperature**: Uses Gaussian membership functions for smooth transitions.
- **Comfort**: Uses Trapezoidal functions.
- **Fan Speed**: Uses a mix of Triangular and Gaussian functions.

### Rule Base Highlights
- IF Temperature is Hot AND Comfort is High THEN Fan Speed is Fast.
- IF Temperature is Cold THEN Fan Speed is Slow.
- IF Temperature is Moderate AND Comfort is Low THEN Fan Speed is Slow.

## Implementation
Located in `modules/smart_fan/routes.py` under the `SmartFanFuzzyEngine` class.
