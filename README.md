# SoftComputing Unified Suite

A production-grade, modular application suite for various Soft Computing controllers using Fuzzy Logic and Machine Learning.

## Architecture

The project uses a **Modular Blueprint Architecture** built with Flask. This allows each controller to operate independently while sharing a unified dashboard and configuration.

### System Components
- **Unified Dashboard**: Central entry point for all modules.
- **Fuzzy Logic Engines**: Each module contains a dedicated fuzzy inference system (FIS) class.
- **Verification Suite**: Built-in health checks for all controller logic.
- **Premium UI**: Modern glassmorphism design for all interfaces.

## Project Directory Structure

```text
root/
├── app.py                # Main Entry Point & Blueprint Registration
├── requirements.txt      # System-wide dependencies
├── modules/              # Sub-project Blueprints
│   ├── diabetes/         # Diabetes Risk Predictor
│   ├── smart_fan/        # Smart Fan Controller
│   ├── smart_street/     # Smart Street Light Controller
│   ├── vehicle_speed/    # Cruise Control System
│   ├── online_exam/      # Difficulty Adjuster
│   └── movies/           # Movie Recommender
├── core/                 # Shared logic & Verification suite
├── docs/                 # Detailed technical documentation
├── static/               # Global assets (CSS, JS, Images)
└── templates/            # Global templates (Dashboard)
```

## Setup & Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Dashboard**:
   ```bash
   python app.py
   ```
   Access the dashboard at `http://127.0.0.1:5000`.

## Detailed Documentation
Technical details for each project are available in the `docs/` directory:
- [Diabetes Logic](docs/diabetes.md)
- [Smart Fan Logic](docs/smart_fan.md)
- [Street Light Logic](docs/smart_street.md)
- [Cruise Control Logic](docs/vehicle_speed.md)
- [Exam Adjustment Logic](docs/online_exam.md)
- [Movie Recommendation Logic](docs/movies.md)

## Verification
Use the **"Verify System"** button on the dashboard to run a real-time health check on all registered modules.
