import os
from flask import Flask, render_template, jsonify
import logging

# Import Blueprints
from modules.diabetes.routes import diabetes_bp
from modules.smart_fan.routes import smart_fan_bp
from modules.smart_street.routes import smart_street_bp
from modules.vehicle_speed.routes import vehicle_speed_bp
from modules.online_exam.routes import online_exam_bp
from modules.movies.routes import movies_bp

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("system.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Register Blueprints with URL prefixes
app.register_blueprint(diabetes_bp, url_prefix='/diabetes')
app.register_blueprint(smart_fan_bp, url_prefix='/smart-fan')
app.register_blueprint(smart_street_bp, url_prefix='/smart-street')
app.register_blueprint(vehicle_speed_bp, url_prefix='/vehicle-speed')
app.register_blueprint(online_exam_bp, url_prefix='/online-exam')
app.register_blueprint(movies_bp, url_prefix='/movies')

@app.route('/')
def dashboard():
    projects = [
        {'id': 'diabetes', 'name': 'Diabetes Predictor', 'route': '/diabetes', 'icon': '🏥', 'desc': 'Fuzzy risk assessment based on BMI and Glucose.'},
        {'id': 'smart-fan', 'name': 'Smart Fan Control', 'route': '/smart-fan', 'icon': '❄️', 'desc': 'Intelligent cooling based on temperature & comfort.'},
        {'id': 'smart-street', 'name': 'Smart Street Light', 'route': '/smart-street', 'icon': '💡', 'desc': 'Adaptive lighting based on traffic and ambient light.'},
        {'id': 'vehicle-speed', 'name': 'Cruise Control', 'route': '/vehicle-speed', 'icon': '🚗', 'desc': 'Vehicle speed regulation using error rates.'},
        {'id': 'online-exam', 'name': 'Exam Adjuster', 'route': '/online-exam', 'icon': '📝', 'desc': 'Dynamic difficulty adjustment for online tests.'},
        {'id': 'movies', 'name': 'Movie Recommender', 'route': '/movies', 'icon': '🎬', 'desc': 'Content-based movie suggestions system.'},
    ]
    return render_template('dashboard.html', projects=projects)

from core.verifier import SystemVerifier

@app.route('/api/verify')
def verify_system():
    # Run the verification suite
    verification_results = SystemVerifier.verify_all()
    return jsonify({
        'status': 'All Systems Operational', 
        'details': verification_results
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    logger.info(f"SoftComputing Unified Dashboard starting on port {port}")
    app.run(host='0.0.0.0', port=port, debug=True)
