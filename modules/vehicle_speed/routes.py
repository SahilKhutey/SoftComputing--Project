import os
from flask import Blueprint, render_template, request, jsonify
from .fuzzy_logic import VehicleFuzzyController
import logging

logger = logging.getLogger(__name__)
vehicle_speed_bp = Blueprint('vehicle_speed', __name__, template_folder='templates', static_folder='static')

controller = VehicleFuzzyController()

@vehicle_speed_bp.route('/')
def index():
    return render_template('index.html')

@vehicle_speed_bp.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        error = float(data.get('speed_error', 0))
        rate = float(data.get('error_rate', 0))
        throttle = controller.predict(error, rate)
        return jsonify({
            'status': 'success',
            'throttle': round(throttle, 2),
            'inputs': {'speed_error': error, 'error_rate': rate}
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400
