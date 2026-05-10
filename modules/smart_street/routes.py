import os
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
from flask import Blueprint, render_template, request, jsonify
import logging

logger = logging.getLogger(__name__)
smart_street_bp = Blueprint('smart_street', __name__, template_folder='templates', static_folder='static')

class SmartStreetFuzzyEngine:
    def __init__(self):
        self.system = self._build_system()
        self.simulation = ctrl.ControlSystemSimulation(self.system)

    def _build_system(self):
        ambient = ctrl.Antecedent(np.arange(0, 1001, 1), 'ambient')
        traffic = ctrl.Antecedent(np.arange(0, 11, 1), 'traffic')
        intensity = ctrl.Consequent(np.arange(0, 101, 1), 'intensity')

        ambient['dark'] = fuzz.trapmf(ambient.universe, [0, 0, 100, 300])
        ambient['dim'] = fuzz.trimf(ambient.universe, [200, 400, 600])
        ambient['bright'] = fuzz.trapmf(ambient.universe, [500, 700, 1000, 1000])

        traffic['low'] = fuzz.trimf(traffic.universe, [0, 0, 4])
        traffic['medium'] = fuzz.trimf(traffic.universe, [3, 5, 7])
        traffic['high'] = fuzz.trimf(traffic.universe, [6, 10, 10])

        intensity['low'] = fuzz.trimf(intensity.universe, [0, 0, 30])
        intensity['medium'] = fuzz.trimf(intensity.universe, [20, 50, 70])
        intensity['high'] = fuzz.trimf(intensity.universe, [60, 100, 100])

        rules = [
            ctrl.Rule(ambient['bright'] & traffic['low'], intensity['low']),
            ctrl.Rule(ambient['bright'] & traffic['medium'], intensity['low']),
            ctrl.Rule(ambient['bright'] & traffic['high'], intensity['low']),
            ctrl.Rule(ambient['dim'] & traffic['low'], intensity['low']),
            ctrl.Rule(ambient['dim'] & traffic['medium'], intensity['medium']),
            ctrl.Rule(ambient['dim'] & traffic['high'], intensity['high']),
            ctrl.Rule(ambient['dark'] & traffic['low'], intensity['medium']),
            ctrl.Rule(ambient['dark'] & traffic['medium'], intensity['high']),
            ctrl.Rule(ambient['dark'] & traffic['high'], intensity['high']),
        ]

        return ctrl.ControlSystem(rules)

    def compute(self, ambient_val, traffic_val):
        self.simulation.input['ambient'] = float(ambient_val)
        self.simulation.input['traffic'] = float(traffic_val)
        self.simulation.compute()
        return round(self.simulation.output.get('intensity', 0), 2)

fuzzy_engine = SmartStreetFuzzyEngine()

@smart_street_bp.route('/')
def index():
    return render_template('index.html')

@smart_street_bp.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        ambient = data.get('ambient', 500)
        traffic = data.get('traffic', 5)
        intensity = fuzzy_engine.compute(ambient, traffic)
        status = "Optimized"
        if intensity > 70: status = "High Demand"
        elif intensity < 30: status = "Energy Saving"
        return jsonify({'success': True, 'intensity': intensity, 'status': status, 'ambient': ambient, 'traffic': traffic})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
