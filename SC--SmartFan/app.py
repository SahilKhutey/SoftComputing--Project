import os
import io
import base64
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from flask import Flask, render_template, request, jsonify
import logging

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

class SmartFanFuzzyEngine:
    def __init__(self):
        self.temperature, self.comfort, self.fan_speed = self._define_variables()
        self.system = self._build_system()
        self.simulation = ctrl.ControlSystemSimulation(self.system)

    def _define_variables(self):
        temperature = ctrl.Antecedent(np.arange(0, 41, 0.5), 'temperature')
        comfort = ctrl.Antecedent(np.arange(1, 11, 0.5), 'comfort')
        fan_speed = ctrl.Consequent(np.arange(0, 101, 1), 'fan_speed')

        # Membership Functions
        temperature['cold'] = fuzz.gaussmf(temperature.universe, 10, 5)
        temperature['moderate'] = fuzz.gaussmf(temperature.universe, 25, 5)
        temperature['hot'] = fuzz.gaussmf(temperature.universe, 35, 4)

        comfort['low'] = fuzz.trapmf(comfort.universe, [1, 1, 3, 5])
        comfort['medium'] = fuzz.trapmf(comfort.universe, [3, 5, 6, 8])
        comfort['high'] = fuzz.trapmf(comfort.universe, [6, 8, 10, 10])

        fan_speed['slow'] = fuzz.trimf(fan_speed.universe, [0, 0, 40])
        fan_speed['medium'] = fuzz.gaussmf(fan_speed.universe, 50, 15)
        fan_speed['fast'] = fuzz.trimf(fan_speed.universe, [60, 100, 100])

        return temperature, comfort, fan_speed

    def _build_system(self):
        rules = [
            ctrl.Rule(self.temperature['cold'], self.fan_speed['slow']),
            ctrl.Rule(self.temperature['moderate'] & self.comfort['low'], self.fan_speed['slow']),
            ctrl.Rule(self.temperature['moderate'] & self.comfort['medium'], self.fan_speed['medium']),
            ctrl.Rule(self.temperature['moderate'] & self.comfort['high'], self.fan_speed['fast']),
            ctrl.Rule(self.temperature['hot'] & self.comfort['low'], self.fan_speed['medium']),
            ctrl.Rule(self.temperature['hot'] & self.comfort['medium'], self.fan_speed['fast']),
            ctrl.Rule(self.temperature['hot'] & self.comfort['high'], self.fan_speed['fast']),
            ctrl.Rule(self.temperature['cold'] & self.comfort['high'], self.fan_speed['medium']),
        ]
        return ctrl.ControlSystem(rules)

    def compute(self, temp_val, comfort_val):
        try:
            self.simulation.input['temperature'] = temp_val
            self.simulation.input['comfort'] = comfort_val
            self.simulation.compute()
            return round(self.simulation.output.get('fan_speed', 0), 2)
        except Exception as e:
            logger.error(f"Fuzzy Computation Error: {e}")
            return 0

    def get_plots(self):
        plots = {}
        for var, title, labels in [
            (self.temperature, 'Temperature Membership', ['cold', 'moderate', 'hot']),
            (self.comfort, 'Comfort Level Membership', ['low', 'medium', 'high']),
            (self.fan_speed, 'Fan Speed Membership', ['slow', 'medium', 'fast'])
        ]:
            fig, ax = plt.subplots(figsize=(6, 3))
            for label in labels:
                ax.plot(var.universe, var[label].mf, label=label)
            ax.set_title(title)
            ax.legend()
            
            img = io.BytesIO()
            fig.savefig(img, format='png', bbox_inches='tight', transparent=True)
            img.seek(0)
            plots[var.label] = base64.b64encode(img.getvalue()).decode('utf8')
            plt.close(fig)
        return plots

# Initialize Engine
fuzzy_engine = SmartFanFuzzyEngine()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        temp_val = float(data.get('temperature', 25))
        comfort_val = float(data.get('comfort', 5))

        result = fuzzy_engine.compute(temp_val, comfort_val)
        
        category = "Medium"
        if result < 35: category = "Slow"
        elif result > 65: category = "Fast"

        logger.info(f"Smart Fan Control: Temp={temp_val}, Comfort={comfort_val} -> Speed={result}% ({category})")

        return jsonify({
            'success': True,
            'fan_speed': result,
            'category': category
        })
    except Exception as e:
        logger.error(f"Prediction Route Error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/plots')
def get_plots():
    return jsonify(fuzzy_engine.get_plots())

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5004))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    logger.info(f"Starting Smart Fan Controller on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)

