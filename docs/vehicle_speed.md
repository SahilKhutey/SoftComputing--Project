# Vehicle Speed Controller (Cruise Control) Logic

## Overview
A cruise control system that regulates vehicle speed by adjusting the throttle based on the difference between target and actual speed.

## Fuzzy Inference System (FIS)

### Input Variables
1.  **Speed Error (km/h)**
    - Difference between set point and current speed.
    - Categories: Negative Big, Zero, Positive Big
2.  **Error Rate (km/h per sec)**
    - How fast the error is changing.
    - Categories: Decreasing, Stable, Increasing

### Output Variable
- **Throttle Adjustment (%)**
  - Range: -20 to 100
  - Categories: Brake, Maintain, Accelerate

### Implementation
This module uses a modular controller defined in `modules/vehicle_speed/fuzzy_logic.py`, separated from the web routes in `routes.py`.
