import os
from flask import Flask, render_template, request, jsonify
from fuzzy_logic import VehicleFuzzyController
import logging

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Initialize the fuzzy controller
controller = VehicleFuzzyController()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400

        error = float(data.get('speed_error', 0))
        rate = float(data.get('error_rate', 0))
        
        throttle = controller.predict(error, rate)
        
        logger.info(f"Vehicle Control: Error={error}, Rate={rate} -> Throttle={throttle}")

        return jsonify({
            'status': 'success',
            'throttle': round(throttle, 2),
            'inputs': {
                'speed_error': error,
                'error_rate': rate
            }
        })
    except Exception as e:
        logger.error(f"Prediction Route Error: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5005))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    logger.info(f"Starting Vehicle Speed Controller on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)

