import os
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
from flask import Blueprint, render_template, request, jsonify
import logging

# Configure Logging
logger = logging.getLogger(__name__)

diabetes_bp = Blueprint('diabetes', __name__, template_folder='templates', static_folder='static')

class DiabetesFuzzyEngine:
    def __init__(self):
        self.system = self._build_system()
        self.simulation = ctrl.ControlSystemSimulation(self.system)

    def _build_system(self):
        bmi = ctrl.Antecedent(np.arange(15, 46, 1), 'bmi')
        glucose = ctrl.Antecedent(np.arange(70, 201, 1), 'glucose')
        risk = ctrl.Consequent(np.arange(0, 101, 1), 'risk')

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
        self.simulation.input['bmi'] = bmi_val
        self.simulation.input['glucose'] = glucose_val
        self.simulation.compute()
        return round(self.simulation.output.get('risk', 0), 2)

fuzzy_engine = DiabetesFuzzyEngine()

@diabetes_bp.route('/')
def index():
    return render_template('index.html')

@diabetes_bp.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        bmi_val = float(data.get('bmi', 25))
        glucose_val = float(data.get('glucose', 100))
        risk_score = fuzzy_engine.predict(bmi_val, glucose_val)
        return jsonify({'success': True, 'risk': risk_score, 'bmi': bmi_val, 'glucose': glucose_val})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400
