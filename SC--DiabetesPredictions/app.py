import os
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
from flask import Flask, render_template, request, jsonify
import logging

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

class DiabetesFuzzyEngine:
    def __init__(self):
        self.system = self._build_system()
        self.simulation = ctrl.ControlSystemSimulation(self.system)

    def _build_system(self):
        # Universe definitions
        bmi = ctrl.Antecedent(np.arange(15, 46, 1), 'bmi')
        glucose = ctrl.Antecedent(np.arange(70, 201, 1), 'glucose')
        risk = ctrl.Consequent(np.arange(0, 101, 1), 'risk')

        # Membership Functions
        bmi['low'] = fuzz.trapmf(bmi.universe, [15, 15, 17, 19])
        bmi['normal'] = fuzz.trimf(bmi.universe, [18, 22, 25])
        bmi['high'] = fuzz.trimf(bmi.universe, [24, 28, 32])
        bmi['very_high'] = fuzz.trapmf(bmi.universe, [30, 35, 45, 45])

        glucose['normal'] = fuzz.trapmf(glucose.universe, [70, 70, 90, 100])
        glucose['prediabetic'] = fuzz.trimf(glucose.universe, [95, 110, 125])
        glucose['diabetic'] = fuzz.trapmf(glucose.universe, [120, 140, 200, 200])

        risk['low'] = fuzz.trimf(risk.universe, [0, 0, 30])
        risk['medium'] = fuzz.trimf(risk.universe, [20, 40, 60])
        risk['high'] = fuzz.trimf(risk.universe, [50, 70, 85])
        risk['very_high'] = fuzz.trimf(risk.universe, [75, 100, 100])

        # Rule Base
        rules = [
            ctrl.Rule(bmi['normal'] & glucose['normal'], risk['low']),
            ctrl.Rule(bmi['low'] & glucose['normal'], risk['low']),
            ctrl.Rule(bmi['high'] & glucose['normal'], risk['medium']),
            ctrl.Rule(bmi['normal'] & glucose['prediabetic'], risk['medium']),
            ctrl.Rule(bmi['high'] & glucose['prediabetic'], risk['high']),
            ctrl.Rule(bmi['very_high'] & glucose['normal'], risk['high']),
            ctrl.Rule(glucose['diabetic'], risk['very_high']),
            ctrl.Rule(bmi['very_high'] & glucose['prediabetic'], risk['very_high']),
        ]

        return ctrl.ControlSystem(rules)

    def predict(self, bmi_val, glucose_val):
        try:
            self.simulation.input['bmi'] = bmi_val
            self.simulation.input['glucose'] = glucose_val
            self.simulation.compute()
            return round(self.simulation.output.get('risk', 0), 2)
        except Exception as e:
            logger.error(f"Fuzzy Computation Error: {e}")
            raise

# Initialize Fuzzy Engine
fuzzy_engine = DiabetesFuzzyEngine()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400

        bmi_val = float(data.get('bmi', 25))
        glucose_val = float(data.get('glucose', 100))

        risk_score = fuzzy_engine.predict(bmi_val, glucose_val)
        
        logger.info(f"Prediction: BMI={bmi_val}, Glucose={glucose_val} -> Risk={risk_score}")

        return jsonify({
            'success': True,
            'risk': risk_score,
            'bmi': bmi_val,
            'glucose': glucose_val
        })
    except ValueError as ve:
        return jsonify({'success': False, 'error': f"Invalid input: {ve}"}), 400
    except Exception as e:
        logger.error(f"Prediction Route Error: {e}")
        return jsonify({'success': False, 'error': 'An internal error occurred'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    logger.info(f"Starting Diabetes Risk Predictor on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)

