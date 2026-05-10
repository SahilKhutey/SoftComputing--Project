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

class OnlineExamFuzzyEngine:
    def __init__(self):
        self.system = self._build_system()
        self.simulation = ctrl.ControlSystemSimulation(self.system, flush_after_run=True)

    def _build_system(self):
        # Define universes
        score = ctrl.Antecedent(np.arange(0, 101, 1), 'score')
        time = ctrl.Antecedent(np.arange(0, 61, 1), 'time')
        difficulty = ctrl.Consequent(np.arange(0, 11, 1), 'difficulty')

        # Membership functions
        score['low'] = fuzz.trimf(score.universe, [0, 0, 50])
        score['medium'] = fuzz.trimf(score.universe, [30, 50, 70])
        score['high'] = fuzz.trimf(score.universe, [60, 100, 100])

        time['fast'] = fuzz.trimf(time.universe, [0, 0, 20])
        time['moderate'] = fuzz.trimf(time.universe, [10, 30, 50])
        time['slow'] = fuzz.trimf(time.universe, [40, 60, 60])

        difficulty['easy'] = fuzz.trimf(difficulty.universe, [0, 0, 5])
        difficulty['medium'] = fuzz.trimf(difficulty.universe, [3, 5, 7])
        difficulty['hard'] = fuzz.trimf(difficulty.universe, [5, 10, 10])

        # Rule base
        rules = [
            ctrl.Rule(score['high'] & time['fast'], difficulty['hard']),
            ctrl.Rule(score['high'] & time['moderate'], difficulty['hard']),
            ctrl.Rule(score['medium'] & time['moderate'], difficulty['medium']),
            ctrl.Rule(score['medium'] & time['fast'], difficulty['hard']),
            ctrl.Rule(score['low'] & time['slow'], difficulty['easy']),
            ctrl.Rule(score['low'] & time['moderate'], difficulty['easy']),
            ctrl.Rule(score['high'] & time['slow'], difficulty['medium']),
            ctrl.Rule(score['low'] & time['fast'], difficulty['medium']),
            ctrl.Rule(score['medium'] & time['moderate'], difficulty['medium'])
        ]

        return ctrl.ControlSystem(rules)

    def compute(self, input_score, input_time):
        try:
            self.simulation.input['score'] = max(0, min(100, input_score))
            self.simulation.input['time'] = max(0, min(60, input_time))
            self.simulation.compute()
            return round(float(self.simulation.output.get('difficulty', 5.0)), 2)
        except Exception as e:
            logger.error(f"Fuzzy Computation Error: {e}")
            return 5.0

# Initialize Engine
fuzzy_engine = OnlineExamFuzzyEngine()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400

        input_score = float(data.get('score', 50))
        input_time = float(data.get('time', 30))

        result = fuzzy_engine.compute(input_score, input_time)
        
        # Labeling logic
        label = "Medium"
        if result < 3.5:
            label = "Easy"
        elif result > 6.5:
            label = "Hard"

        logger.info(f"Exam Adjustment: Score={input_score}, Time={input_time} -> Difficulty={result} ({label})")

        return jsonify({
            'success': True,
            'difficulty': result,
            'label': label,
            'score': input_score,
            'time': input_time
        })
    except Exception as e:
        logger.error(f"Prediction Route Error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5002))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    logger.info(f"Starting Online Exam Adjuster on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)

