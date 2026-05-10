import os
from flask import Blueprint, render_template, request, jsonify
from .logic import MovieRecommender
import logging

logger = logging.getLogger(__name__)
movies_bp = Blueprint('movies', __name__, template_folder='templates', static_folder='static')

recommender = MovieRecommender()

@movies_bp.route('/')
def index():
    return render_template('index.html')

@movies_bp.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        imdb_val = data.get('imdb', 5)
        genre_val = data.get('genre', 5)
        enjoyment = recommender.predict(imdb_val, genre_val)
        return jsonify({'imdb': imdb_val, 'genre': genre_val, 'enjoyment': enjoyment, 'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500
