# Movie Recommendation Engine Logic

## Overview
A recommendation system that predicts user enjoyment for a movie based on its IMDB rating and the user's affinity for the genre.

## Logic Engine

### Parameters
1.  **IMDB Rating (1-10)**
    - User's preference for high-rated critically acclaimed films.
2.  **Genre Affinity (1-10)**
    - How much the user typically enjoys the specific genre of the movie.

### Processing
The engine uses a weighted scoring mechanism (simulating fuzzy logic) to calculate an **Enjoyment Score**.

## Implementation
- **Logic**: `modules/movies/logic.py`
- **Interface**: `modules/movies/routes.py`
