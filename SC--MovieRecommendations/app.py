import os
from flask import Flask, request, jsonify, render_template
from logic import MovieRecommender
import logging

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
recommender = MovieRecommender()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400

        imdb_val = data.get('imdb', 5)
        genre_val = data.get('genre', 5)
        
        enjoyment = recommender.predict(imdb_val, genre_val)
        
        logger.info(f"Movie Recommendation: IMDB={imdb_val}, Genre={genre_val} -> Enjoyment={enjoyment}")

        return jsonify({
            'imdb': imdb_val,
            'genre': genre_val,
            'enjoyment': enjoyment,
            'status': 'success'
        })
    except Exception as e:
        logger.error(f"Prediction Route Error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    logger.info(f"Starting Movie Recommender on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)

