# Smart Street Light Intensity Controller Logic

## Overview
Optimizes street lighting intensity based on environmental light and traffic density to save energy while maintaining safety.

## Fuzzy Inference System (FIS)

### Input Variables
1.  **Ambient Light (Lux)**
    - Range: 0 to 1000
    - Categories: Dark, Dim, Bright
2.  **Traffic Density (Scale 0-10)**
    - Range: 0 to 10
    - Categories: Low, Medium, High

### Output Variable
- **Light Intensity (%)**
  - Range: 0 to 100
  - Categories: Low, Medium, High

### Rule Base Highlights
- IF Ambient is Bright THEN Intensity is Low (regardless of traffic).
- IF Ambient is Dark AND Traffic is High THEN Intensity is High.
- IF Ambient is Dim AND Traffic is Medium THEN Intensity is Medium.

## Implementation
Encapsulated in `modules/smart_street/routes.py` via the `SmartStreetFuzzyEngine` class.
