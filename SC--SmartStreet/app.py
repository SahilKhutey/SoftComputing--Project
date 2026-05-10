import os
from flask import Flask, render_template, request, jsonify
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import logging

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

class SmartStreetFuzzyEngine:
    def __init__(self):
        self.system = self._build_system()
        self.simulation = ctrl.ControlSystemSimulation(self.system)

    def _build_system(self):
        # Define Universe
        ambient = ctrl.Antecedent(np.arange(0, 1001, 1), 'ambient')
        traffic = ctrl.Antecedent(np.arange(0, 11, 1), 'traffic')
        intensity = ctrl.Consequent(np.arange(0, 101, 1), 'intensity')

        # Membership Functions
        ambient['dark'] = fuzz.trapmf(ambient.universe, [0, 0, 100, 300])
        ambient['dim'] = fuzz.trimf(ambient.universe, [200, 400, 600])
        ambient['bright'] = fuzz.trapmf(ambient.universe, [500, 700, 1000, 1000])

        traffic['low'] = fuzz.trimf(traffic.universe, [0, 0, 4])
        traffic['medium'] = fuzz.trimf(traffic.universe, [3, 5, 7])
        traffic['high'] = fuzz.trimf(traffic.universe, [6, 10, 10])

        intensity['low'] = fuzz.trimf(intensity.universe, [0, 0, 30])
        intensity['medium'] = fuzz.trimf(intensity.universe, [20, 50, 70])
        intensity['high'] = fuzz.trimf(intensity.universe, [60, 100, 100])

        # Rule Base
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
        try:
            self.simulation.input['ambient'] = float(ambient_val)
            self.simulation.input['traffic'] = float(traffic_val)
            self.simulation.compute()
            return round(self.simulation.output.get('intensity', 0), 2)
        except Exception as e:
            logger.error(f"Fuzzy Computation Error: {e}")
            return 0

# Initialize Engine
fuzzy_engine = SmartStreetFuzzyEngine()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400

        ambient = data.get('ambient', 500)
        traffic = data.get('traffic', 5)
        
        intensity = fuzzy_engine.compute(ambient, traffic)
        
        # Status logic
        status = "Optimized"
        if intensity > 70:
            status = "High Demand"
        elif intensity < 30:
            status = "Energy Saving"
            
        logger.info(f"Smart Street Control: Ambient={ambient}, Traffic={traffic} -> Intensity={intensity}%")

        return jsonify({
            'success': True,
            'intensity': intensity,
            'status': status,
            'ambient': ambient,
            'traffic': traffic
        })
    except Exception as e:
        logger.error(f"Prediction Route Error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5003))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    logger.info(f"Starting Smart Street Controller on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)

