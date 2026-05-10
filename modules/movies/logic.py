import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

class MovieRecommender:
    def __init__(self):
        # 1. Universe Definition
        self.imdb = ctrl.Antecedent(np.linspace(0, 10, 101), 'imdb')
        self.genre = ctrl.Antecedent(np.linspace(0, 10, 101), 'genre')
        self.enjoyment = ctrl.Consequent(np.linspace(0, 100, 101), 'enjoyment')

        # 2. Membership Functions
        # IMDb (hybrid)
        self.imdb['poor'] = fuzz.trapmf(self.imdb.universe, [0, 0, 2, 4])
        self.imdb['average'] = fuzz.gaussmf(self.imdb.universe, 5, 1.2)
        self.imdb['excellent'] = fuzz.trapmf(self.imdb.universe, [6, 8, 10, 10])

        # Genre (dominant sharper)
        self.genre['low'] = fuzz.trapmf(self.genre.universe, [0, 0, 2, 4])
        self.genre['medium'] = fuzz.trimf(self.genre.universe, [3, 5, 7])
        self.genre['high'] = fuzz.trapmf(self.genre.universe, [6, 8, 10, 10])

        # Enjoyment (output smoother)
        self.enjoyment['low'] = fuzz.trapmf(self.enjoyment.universe, [0, 0, 20, 40])
        self.enjoyment['medium'] = fuzz.trimf(self.enjoyment.universe, [30, 55, 75])
        self.enjoyment['high'] = fuzz.trapmf(self.enjoyment.universe, [60, 80, 100, 100])

        # 3. Rule Base
        rule1 = ctrl.Rule(self.genre['low'], self.enjoyment['low'], label='GenreKill')
        rule1.weight = 1.0

        rule2 = ctrl.Rule(self.genre['medium'] & self.imdb['poor'], self.enjoyment['low'])
        rule2.weight = 0.8

        rule3 = ctrl.Rule(self.genre['medium'] & self.imdb['average'], self.enjoyment['medium'])
        rule3.weight = 0.9

        rule4 = ctrl.Rule(self.genre['medium'] & self.imdb['excellent'], self.enjoyment['medium'])
        rule4.weight = 0.7

        rule5 = ctrl.Rule(self.genre['high'] & self.imdb['poor'], self.enjoyment['medium'])
        rule5.weight = 0.85

        rule6 = ctrl.Rule(self.genre['high'] & self.imdb['average'], self.enjoyment['high'])
        rule6.weight = 1.0

        rule7 = ctrl.Rule(self.genre['high'] & self.imdb['excellent'], self.enjoyment['high'])
        rule7.weight = 1.0

        # 4. System
        self.system = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5, rule6, rule7])
        self.simulation = ctrl.ControlSystemSimulation(self.system)

    def predict(self, imdb_val, genre_val):
        """
        Predict enjoyment based on IMDb rating and Genre match.
        """
        try:
            self.simulation.input['imdb'] = float(imdb_val)
            self.simulation.input['genre'] = float(genre_val)
            self.simulation.compute()
            return round(self.simulation.output['enjoyment'], 2)
        except Exception as e:
            print(f"Error in prediction: {e}")
            return 0.0

if __name__ == "__main__":
    recommender = MovieRecommender()
    test_cases = [(9.5, 1.0), (3.0, 9.0), (7.5, 7.5)]
    for i, g in test_cases:
        print(f"IMDb={i}, Genre={g} => Enjoyment={recommender.predict(i, g)}")
