import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

class VehicleFuzzyController:
    def __init__(self):
        # 1. New Antecedent/Consequent objects hold universe variables and membership functions
        self.speed_error = ctrl.Antecedent(np.arange(-40, 41, 1), 'speed_error')
        self.error_rate = ctrl.Antecedent(np.arange(-10, 11, 1), 'error_rate')
        self.throttle = ctrl.Consequent(np.arange(-100, 101, 1), 'throttle')

        # 2. Membership functions
        # Speed Error
        self.speed_error['NB'] = fuzz.trimf(self.speed_error.universe, [-40, -40, -20])
        self.speed_error['NS'] = fuzz.trimf(self.speed_error.universe, [-30, -15, 0])
        self.speed_error['Z']  = fuzz.trimf(self.speed_error.universe, [-5, 0, 5])
        self.speed_error['PS'] = fuzz.trimf(self.speed_error.universe, [0, 15, 30])
        self.speed_error['PB'] = fuzz.trimf(self.speed_error.universe, [20, 40, 40])

        # Error Rate
        self.error_rate['NB'] = fuzz.trimf(self.error_rate.universe, [-10, -10, -5])
        self.error_rate['NS'] = fuzz.trimf(self.error_rate.universe, [-8, -4, 0])
        self.error_rate['Z']  = fuzz.trimf(self.error_rate.universe, [-1, 0, 1])
        self.error_rate['PS'] = fuzz.trimf(self.error_rate.universe, [0, 4, 8])
        self.error_rate['PB'] = fuzz.trimf(self.error_rate.universe, [5, 10, 10])

        # Throttle Output
        self.throttle['NB'] = fuzz.trimf(self.throttle.universe, [-100, -100, -50])
        self.throttle['NS'] = fuzz.trimf(self.throttle.universe, [-80, -40, 0])
        self.throttle['Z']  = fuzz.trimf(self.throttle.universe, [-10, 0, 10])
        self.throttle['PS'] = fuzz.trimf(self.throttle.universe, [0, 40, 80])
        self.throttle['PB'] = fuzz.trimf(self.throttle.universe, [50, 100, 100])

        # 3. Rules
        labels = ['NB', 'NS', 'Z', 'PS', 'PB']
        rule_matrix = [
            ['NB','NB','NS','NS','Z'],
            ['NB','NS','NS','Z','PS'],
            ['NS','NS','Z','PS','PS'],
            ['NS','Z','PS','PS','PB'],
            ['Z','PS','PS','PB','PB']
        ]

        rules = []
        for i, e_label in enumerate(labels):
            for j, de_label in enumerate(labels):
                output_label = rule_matrix[i][j]
                rule = ctrl.Rule(self.speed_error[e_label] & self.error_rate[de_label],
                                 self.throttle[output_label])
                rules.append(rule)

        # 4. Control System Creation and Simulation
        self.cruise_ctrl = ctrl.ControlSystem(rules)
        self.sim = ctrl.ControlSystemSimulation(self.cruise_ctrl)

    def predict(self, error, rate):
        """
        Predicts the throttle output based on speed error and error rate.
        :param error: Speed Error (float)
        :param rate: Error Rate (float)
        :return: Throttle value (float)
        """
        try:
            self.sim.input['speed_error'] = np.clip(error, -40, 40)
            self.sim.input['error_rate'] = np.clip(rate, -10, 10)
            self.sim.compute()
            return float(self.sim.output['throttle'])
        except Exception as e:
            print(f"Error in prediction: {e}")
            return 0.0

if __name__ == "__main__":
    controller = VehicleFuzzyController()
    print(f"Test prediction (0, 0): {controller.predict(0, 0)}")
    print(f"Test prediction (20, 5): {controller.predict(20, 5)}")
