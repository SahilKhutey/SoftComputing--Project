```python
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# Define universes
score = ctrl.Antecedent(np.arange(0, 101, 1), 'score')
time = ctrl.Antecedent(np.arange(0, 61, 1), 'time')
difficulty = ctrl.Consequent(np.arange(0, 11, 1), 'difficulty')

# Membership functions

# Score
score['low'] = fuzz.trimf(score.universe, [0, 0, 50])
score['medium'] = fuzz.trimf(score.universe, [30, 50, 70])
score['high'] = fuzz.trimf(score.universe, [60, 100, 100])

# Time
time['fast'] = fuzz.trimf(time.universe, [0, 0, 20])
time['moderate'] = fuzz.trimf(time.universe, [10, 30, 50])
time['slow'] = fuzz.trimf(time.universe, [40, 60, 60])

# Difficulty
difficulty['easy'] = fuzz.trimf(difficulty.universe, [0, 0, 5])
difficulty['medium'] = fuzz.trimf(difficulty.universe, [3, 5, 7])
difficulty['hard'] = fuzz.trimf(difficulty.universe, [5, 10, 10])

# Rule base (core intelligence)
rules = [

    # Strong performance
    ctrl.Rule(score['high'] & time['fast'], difficulty['hard']),
    ctrl.Rule(score['high'] & time['moderate'], difficulty['hard']),

    # Average performance
    ctrl.Rule(score['medium'] & time['moderate'], difficulty['medium']),
    ctrl.Rule(score['medium'] & time['fast'], difficulty['hard']),

    # Weak performance
    ctrl.Rule(score['low'] & time['slow'], difficulty['easy']),
    ctrl.Rule(score['low'] & time['moderate'], difficulty['easy']),

    # Mixed cases
    ctrl.Rule(score['high'] & time['slow'], difficulty['medium']),
    ctrl.Rule(score['low'] & time['fast'], difficulty['medium']),
    ctrl.Rule(score['medium'] & time['moderate'], difficulty['medium'])
]

# Build system
system = ctrl.ControlSystem(rules)
sim = ctrl.ControlSystemSimulation(system)
sim = ctrl.ControlSystemSimulation(system, flush_after_run=True)
```


```python
tests = [
    (90, 10),  # fast + correct
    (85, 40),  # correct but slow
    (50, 30),  # average
    (30, 50),  # weak + slow
    (40, 10)   # weak but fast guess
]

for s, t in tests:
    sim.input['score'] = s
    sim.input['time'] = t
    sim.compute()
    print(f"Score={s}, Time={t} → Difficulty={sim.output['difficulty']:.2f}")
```

    Score=90, Time=10 → Difficulty=8.06
    Score=85, Time=40 → Difficulty=8.06
    Score=50, Time=30 → Difficulty=5.00
    Score=30, Time=50 → Difficulty=2.04
    Score=40, Time=10 → Difficulty=7.33
    


```python
score.view()
time.view()
difficulty.view()
plt.show()
```

    C:\Users\User\anaconda3\Lib\site-packages\skfuzzy\control\fuzzyvariable.py:125: UserWarning: FigureCanvasAgg is non-interactive, and thus cannot be shown
      fig.show()
    


    
![png](output_2_1.png)
    



    
![png](output_2_2.png)
    



    
![png](output_2_3.png)
    



```python
x = np.arange(0, 101, 5)
y = np.arange(0, 61, 5)
X, Y = np.meshgrid(x, y)
Z = np.zeros_like(X, dtype=float)
for i in range(len(x)):
    for j in range(len(y)):
        sim.input['score'] = X[j, i]
        sim.input['time'] = Y[j, i]

        sim.compute()

        if 'difficulty' in sim.output:
            Z[j, i] = sim.output['difficulty']
        else:
            Z[j, i] = np.nan  # safe fallback

        sim.reset()  # VERY IMPORTANT

from mpl_toolkits.mplot3d import Axes3D
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

ax.plot_surface(X, Y, Z)

ax.set_xlabel('Score')
ax.set_ylabel('Time')
ax.set_zlabel('Difficulty')

plt.show()
```


    
![png](output_3_0.png)
    



```python
scores = np.arange(0, 101, 1)
output = []

for s in scores:
    sim.input['score'] = s
    sim.input['time'] = 30
    sim.compute()
    output.append(sim.output['difficulty'])

plt.plot(scores, output)
plt.xlabel("Score")
plt.ylabel("Difficulty")
plt.title("Difficulty vs Score (Time=30)")
plt.show()
```


    
![png](output_4_0.png)
    



```python
x = np.arange(0, 101, 2)
y = np.arange(0, 61, 2)
X, Y = np.meshgrid(x, y)

Z = np.zeros_like(X, dtype=float)

sim = ctrl.ControlSystemSimulation(system, flush_after_run=True)

for i in range(len(x)):
    for j in range(len(y)):
        sim.input['score'] = X[j, i]
        sim.input['time'] = Y[j, i]
        sim.compute()
        Z[j, i] = sim.output.get('difficulty', np.nan)

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

ax.plot_surface(X, Y, Z, rstride=1, cstride=1)

ax.set_xlabel('Score')
ax.set_ylabel('Time')
ax.set_zlabel('Difficulty')

plt.show()
```


    
![png](output_5_0.png)
    



```python
times = [10, 30, 50]

for t in times:
    output = []
    scores = np.arange(0, 101, 1)

    for s in scores:
        sim.input['score'] = s
        sim.input['time'] = t
        sim.compute()
        output.append(sim.output.get('difficulty', np.nan))

    plt.plot(scores, output, label=f'Time={t}')

plt.xlabel("Score")
plt.ylabel("Difficulty")
plt.title("Difficulty vs Score at Different Times")
plt.legend()
plt.show()
```


    
![png](output_6_0.png)
    



```python
scores_fixed = [30, 60, 90]

for s in scores_fixed:
    output = []
    times = np.arange(0, 61, 1)

    for t in times:
        sim.input['score'] = s
        sim.input['time'] = t
        sim.compute()
        output.append(sim.output.get('difficulty', np.nan))

    plt.plot(times, output, label=f'Score={s}')

plt.xlabel("Time")
plt.ylabel("Difficulty")
plt.title("Difficulty vs Time at Different Scores")
plt.legend()
plt.show()
```


    
![png](output_7_0.png)
    



```python
plt.figure()

cp = plt.contourf(X, Y, Z, levels=20)
plt.colorbar(cp)

plt.xlabel("Score")
plt.ylabel("Time")
plt.title("Difficulty Contour Map")

plt.show()
```


    
![png](output_8_0.png)
    



```python
sim.input['score'] = 70
sim.input['time'] = 20
sim.compute()

difficulty.view(sim=sim)
plt.show()
```


    
![png](output_9_0.png)
    



```python
plt.imshow(Z, extent=[0,100,0,60], origin='lower', aspect='auto')
plt.colorbar(label='Difficulty')

plt.xlabel("Score")
plt.ylabel("Time")
plt.title("Difficulty Heatmap")

plt.show()
```


    
![png](output_10_0.png)
    



```python

```
