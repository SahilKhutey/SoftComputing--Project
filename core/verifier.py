import logging

logger = logging.getLogger(__name__)

class SystemVerifier:
    @staticmethod
    def verify_all():
        results = {}
        
        # 1. Diabetes Engine
        try:
            from modules.diabetes.routes import fuzzy_engine as diabetes_engine
            res = diabetes_engine.predict(25, 100)
            results['Diabetes Engine'] = f'PASSED (Result: {res}%)'
        except Exception as e:
            results['Diabetes Engine'] = f'FAILED ({str(e)})'

        # 2. Smart Fan Engine
        try:
            from modules.smart_fan.routes import fuzzy_engine as fan_engine
            res = fan_engine.compute(25, 5)
            results['Smart Fan Engine'] = f'PASSED (Result: {res}%)'
        except Exception as e:
            results['Smart Fan Engine'] = f'FAILED ({str(e)})'

        # 3. Smart Street Light
        try:
            from modules.smart_street.routes import fuzzy_engine as street_engine
            res = street_engine.compute(500, 5)
            results['Street Light Engine'] = f'PASSED (Result: {res}%)'
        except Exception as e:
            results['Street Light Engine'] = f'FAILED ({str(e)})'

        # 4. Vehicle Speed
        try:
            from modules.vehicle_speed.routes import controller as vehicle_ctrl
            res = vehicle_ctrl.predict(5, 1)
            results['Cruise Control Engine'] = f'PASSED (Result: {res}%)'
        except Exception as e:
            results['Cruise Control Engine'] = f'FAILED ({str(e)})'

        # 5. Online Exam
        try:
            from modules.online_exam.routes import fuzzy_engine as exam_engine
            res = exam_engine.compute(70, 30)
            results['Exam Adjuster Engine'] = f'PASSED (Result: {res})'
        except Exception as e:
            results['Exam Adjuster Engine'] = f'FAILED ({str(e)})'

        # 6. Movie Recommendation
        try:
            from modules.movies.routes import recommender
            res = recommender.predict(8, 9)
            results['Movie Recommendation'] = f'PASSED (Result: {res})'
        except Exception as e:
            results['Movie Recommendation'] = f'FAILED ({str(e)})'

        return results
