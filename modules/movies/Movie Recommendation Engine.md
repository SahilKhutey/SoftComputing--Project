```python
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# -------------------------------
# 1. Define Variables
# -------------------------------
imdb = ctrl.Antecedent(np.arange(0, 11, 1), 'imdb')
genre = ctrl.Antecedent(np.arange(0, 11, 1), 'genre')
enjoyment = ctrl.Consequent(np.arange(0, 101, 1), 'enjoyment')

# -------------------------------
# 2. Membership Functions
# -------------------------------
imdb['poor'] = fuzz.trimf(imdb.universe, [0, 0, 4])
imdb['average'] = fuzz.trimf(imdb.universe, [3, 5, 7])
imdb['excellent'] = fuzz.trimf(imdb.universe, [6, 10, 10])

genre['low'] = fuzz.trimf(genre.universe, [0, 0, 3])
genre['medium'] = fuzz.trimf(genre.universe, [2, 5, 8])
genre['high'] = fuzz.trimf(genre.universe, [7, 10, 10])

enjoyment['low'] = fuzz.trimf(enjoyment.universe, [0, 0, 40])
enjoyment['medium'] = fuzz.trimf(enjoyment.universe, [30, 55, 75])
enjoyment['high'] = fuzz.trimf(enjoyment.universe, [70, 100, 100])

# -------------------------------
# 3. Rule Base
# -------------------------------
rules = [
    ctrl.Rule(genre['low'], enjoyment['low']),
    ctrl.Rule(genre['medium'] & imdb['poor'], enjoyment['low']),
    ctrl.Rule(genre['medium'] & imdb['average'], enjoyment['medium']),
    ctrl.Rule(genre['medium'] & imdb['excellent'], enjoyment['medium']),
    ctrl.Rule(genre['high'] & imdb['poor'], enjoyment['medium']),
    ctrl.Rule(genre['high'] & imdb['average'], enjoyment['high']),
    ctrl.Rule(genre['high'] & imdb['excellent'], enjoyment['high']),
]

# -------------------------------
# 4. System
# -------------------------------
system = ctrl.ControlSystem(rules)
sim = ctrl.ControlSystemSimulation(system)

# -------------------------------
# 5. Test Cases
# -------------------------------
tests = [
    (9, 1),   # great movie, wrong genre
    (4, 9),   # bad movie, perfect genre
    (7, 7),
    (5, 5),
    (2, 2)
]

print("---- Test Results ----")
for i, g in tests:
    sim.input['imdb'] = i
    sim.input['genre'] = g
    sim.compute()
    print(f"IMDb={i}, Genre={g} => Enjoyment={sim.output['enjoyment']:.2f}")
    sim.reset()

# -------------------------------
# 6. Membership Plots
# -------------------------------
imdb.view()
genre.view()
enjoyment.view()
plt.show()

# -------------------------------
# 7. Surface Plot
# -------------------------------
x = np.arange(0, 11, 1)
y = np.arange(0, 11, 1)

X, Y = np.meshgrid(x, y)
Z = np.zeros_like(X, dtype=float)

for i in range(len(x)):
    for j in range(len(y)):
        sim.input['imdb'] = x[i]
        sim.input['genre'] = y[j]
        sim.compute()
        Z[j, i] = sim.output['enjoyment']
        sim.reset()

from mpl_toolkits.mplot3d import Axes3D

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, Z)

ax.set_xlabel("IMDb Rating")
ax.set_ylabel("Genre Match")
ax.set_zlabel("Enjoyment")

plt.title("Enjoyment Surface")
plt.show()

# -------------------------------
# 8. Sensitivity Graph
# -------------------------------
fixed_imdb = 8
results = []

for g in y:
    sim.input['imdb'] = fixed_imdb
    sim.input['genre'] = g
    sim.compute()
    results.append(sim.output['enjoyment'])
    sim.reset()

plt.plot(y, results)
plt.xlabel("Genre Match")
plt.ylabel("Enjoyment")
plt.title("Enjoyment vs Genre (IMDb=8)")
plt.show()
```

    ---- Test Results ----
    IMDb=9, Genre=1 => Enjoyment=14.44
    IMDb=4, Genre=9 => Enjoyment=88.33
    IMDb=7, Genre=7 => Enjoyment=52.80
    IMDb=5, Genre=5 => Enjoyment=53.33
    IMDb=2, Genre=2 => Enjoyment=16.89
    

    C:\Users\User\anaconda3\Lib\site-packages\skfuzzy\control\fuzzyvariable.py:125: UserWarning: FigureCanvasAgg is non-interactive, and thus cannot be shown
      fig.show()
    


    
![png](output_0_2.png)
    



    
![png](output_0_3.png)
    



    
![png](output_0_4.png)
    



    
![png](output_0_5.png)
    



    
![png](output_0_6.png)
    



```python
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# -------------------------------
# 1. Universe Definition
# -------------------------------
imdb = ctrl.Antecedent(np.linspace(0, 10, 101), 'imdb')
genre = ctrl.Antecedent(np.linspace(0, 10, 101), 'genre')
enjoyment = ctrl.Consequent(np.linspace(0, 100, 101), 'enjoyment')

# -------------------------------
# 2. Advanced Membership Functions
# -------------------------------
# IMDb (hybrid)
imdb['poor'] = fuzz.trapmf(imdb.universe, [0, 0, 2, 4])
imdb['average'] = fuzz.gaussmf(imdb.universe, 5, 1.2)
imdb['excellent'] = fuzz.trapmf(imdb.universe, [6, 8, 10, 10])

# Genre (dominant sharper)
genre['low'] = fuzz.trapmf(genre.universe, [0, 0, 2, 4])
genre['medium'] = fuzz.trimf(genre.universe, [3, 5, 7])
genre['high'] = fuzz.trapmf(genre.universe, [6, 8, 10, 10])

# Enjoyment (output smoother)
enjoyment['low'] = fuzz.trapmf(enjoyment.universe, [0, 0, 20, 40])
enjoyment['medium'] = fuzz.trimf(enjoyment.universe, [30, 55, 75])
enjoyment['high'] = fuzz.trapmf(enjoyment.universe, [60, 80, 100, 100])

# -------------------------------
# 3. Weighted Rules (ADVANCED)
# -------------------------------
rule1 = ctrl.Rule(genre['low'], enjoyment['low'], label='GenreKill')
rule1.weight = 1.0  # strong rule

rule2 = ctrl.Rule(genre['medium'] & imdb['poor'], enjoyment['low'])
rule2.weight = 0.8

rule3 = ctrl.Rule(genre['medium'] & imdb['average'], enjoyment['medium'])
rule3.weight = 0.9

rule4 = ctrl.Rule(genre['medium'] & imdb['excellent'], enjoyment['medium'])
rule4.weight = 0.7

rule5 = ctrl.Rule(genre['high'] & imdb['poor'], enjoyment['medium'])
rule5.weight = 0.85

rule6 = ctrl.Rule(genre['high'] & imdb['average'], enjoyment['high'])
rule6.weight = 1.0

rule7 = ctrl.Rule(genre['high'] & imdb['excellent'], enjoyment['high'])
rule7.weight = 1.0

system = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5, rule6, rule7])
sim = ctrl.ControlSystemSimulation(system)

# -------------------------------
# 4. Explainability Function
# -------------------------------
def explain(imdb_val, genre_val):
    print(f"\n--- Explanation for IMDb={imdb_val}, Genre={genre_val} ---")
    
    for rule in system.rules:
        activation = rule.aggregate_firing[0] if rule.aggregate_firing else None
        print(f"{rule.label if rule.label else 'Rule'} -> Activation: {activation}")

# -------------------------------
# 5. Robust Test Cases
# -------------------------------
test_cases = [
    (9.5, 1.0),
    (3.0, 9.0),
    (7.5, 7.5),
    (5.0, 5.0),
    (2.0, 2.0),
    (8.5, 4.0)
]

print("\n--- Advanced Test Results ---")
for i, g in test_cases:
    sim.input['imdb'] = i
    sim.input['genre'] = g
    sim.compute()
    print(f"IMDb={i}, Genre={g} => Enjoyment={sim.output['enjoyment']:.2f}")
    sim.reset()

# -------------------------------
# 6. High-Resolution Surface Plot
# -------------------------------
x = np.linspace(0, 10, 50)
y = np.linspace(0, 10, 50)

X, Y = np.meshgrid(x, y)
Z = np.zeros_like(X)

for i in range(len(x)):
    for j in range(len(y)):
        sim.input['imdb'] = x[i]
        sim.input['genre'] = y[j]
        sim.compute()
        Z[j, i] = sim.output['enjoyment']
        sim.reset()

from mpl_toolkits.mplot3d import Axes3D

fig = plt.figure(figsize=(10,7))
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, Z)

ax.set_xlabel("IMDb")
ax.set_ylabel("Genre Match")
ax.set_zlabel("Enjoyment")

plt.title("Advanced FIS Surface")
plt.show()

# -------------------------------
# 7. Sensitivity Analysis
# -------------------------------
fixed_genre = 3  # LOW genre case (important insight)
results = []

for i in x:
    sim.input['imdb'] = i
    sim.input['genre'] = fixed_genre
    sim.compute()
    results.append(sim.output['enjoyment'])
    sim.reset()

plt.plot(x, results)
plt.xlabel("IMDb Rating")
plt.ylabel("Enjoyment")
plt.title("IMDb vs Enjoyment (Genre LOW)")
plt.show()
```

    
    --- Advanced Test Results ---
    IMDb=9.5, Genre=1.0 => Enjoyment=15.56
    IMDb=3.0, Genre=9.0 => Enjoyment=62.64
    IMDb=7.5, Genre=7.5 => Enjoyment=83.46
    IMDb=5.0, Genre=5.0 => Enjoyment=53.33
    IMDb=2.0, Genre=2.0 => Enjoyment=15.56
    IMDb=8.5, Genre=4.0 => Enjoyment=53.06
    


    
![png](output_1_1.png)
    



    
![png](output_1_2.png)
    



```python

```
