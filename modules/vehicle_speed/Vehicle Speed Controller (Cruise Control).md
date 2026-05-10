```python
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt
```


```python
speed_error = ctrl.Antecedent(np.arange(-40, 41, 1), 'speed_error')
error_rate = ctrl.Antecedent(np.arange(-10, 11, 1), 'error_rate')

throttle = ctrl.Consequent(np.arange(-100, 101, 1), 'throttle')
```


```python
speed_error['negative'] = fuzz.trimf(speed_error.universe, [-40, -40, 0])
speed_error['zero'] = fuzz.trimf(speed_error.universe, [-5, 0, 5])
speed_error['positive'] = fuzz.trimf(speed_error.universe, [0, 40, 40])
```


```python
error_rate['negative'] = fuzz.trimf(error_rate.universe, [-10, -10, 0])
error_rate['zero'] = fuzz.trimf(error_rate.universe, [-2, 0, 2])
error_rate['positive'] = fuzz.trimf(error_rate.universe, [0, 10, 10])
```


```python
throttle['decrease'] = fuzz.trimf(throttle.universe, [-100, -100, 0])
throttle['maintain'] = fuzz.trimf(throttle.universe, [-10, 0, 10])
throttle['increase'] = fuzz.trimf(throttle.universe, [0, 100, 100])
```


```python
rule1 = ctrl.Rule(speed_error['negative'] & error_rate['negative'], throttle['decrease'])
rule2 = ctrl.Rule(speed_error['negative'] & error_rate['zero'], throttle['decrease'])
rule3 = ctrl.Rule(speed_error['negative'] & error_rate['positive'], throttle['maintain'])
rule4 = ctrl.Rule(speed_error['zero'] & error_rate['negative'], throttle['decrease'])
rule5 = ctrl.Rule(speed_error['zero'] & error_rate['zero'], throttle['maintain'])
rule6 = ctrl.Rule(speed_error['zero'] & error_rate['positive'], throttle['increase'])
rule7 = ctrl.Rule(speed_error['positive'] & error_rate['negative'], throttle['maintain'])
rule8 = ctrl.Rule(speed_error['positive'] & error_rate['zero'], throttle['increase'])
rule9 = ctrl.Rule(speed_error['positive'] & error_rate['positive'], throttle['increase'])
```


```python
cruise_ctrl = ctrl.ControlSystem([
    rule1, rule2, rule3,
    rule4, rule5, rule6,
    rule7, rule8, rule9
])

sim = ctrl.ControlSystemSimulation(cruise_ctrl)
```


```python
test_cases = [
    (-25, -5),   # too fast, correcting
    (-10, 2),    # fast, getting worse
    (0, 0),      # perfect
    (15, -2),    # slow, improving
    (30, 5)      # very slow, getting worse
]

for e, de in test_cases:
    sim.input['speed_error'] = e
    sim.input['error_rate'] = de
    sim.compute()
    
    print(f"Error={e}, Rate={de} → Throttle={sim.output['throttle']:.2f}%")
```

    Error=-25, Rate=-5 → Throttle=-61.11%
    Error=-10, Rate=2 → Throttle=0.00%
    Error=0, Rate=0 → Throttle=0.00%
    Error=15, Rate=-2 → Throttle=0.00%
    Error=30, Rate=5 → Throttle=61.11%
    


```python
speed_error.view()
error_rate.view()
throttle.view()
plt.show()
```

    C:\Users\User\anaconda3\Lib\site-packages\skfuzzy\control\fuzzyvariable.py:125: UserWarning: FigureCanvasAgg is non-interactive, and thus cannot be shown
      fig.show()
    


    
![png](output_8_1.png)
    



    
![png](output_8_2.png)
    



    
![png](output_8_3.png)
    



```python
e_range = np.arange(-40, 41, 2)
de_range = np.arange(-10, 11, 1)

X, Y = np.meshgrid(e_range, de_range)
Z = np.zeros_like(X)

for i in range(len(de_range)):
    for j in range(len(e_range)):
        sim.input['speed_error'] = X[i, j]
        sim.input['error_rate'] = Y[i, j]
        sim.compute()
        Z[i, j] = sim.output['throttle']

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, Z)

ax.set_xlabel('Speed Error')
ax.set_ylabel('Error Rate')
ax.set_zlabel('Throttle')

plt.show()
```


    
![png](output_9_0.png)
    



```python
#Speed Error
speed_error['NB'] = fuzz.trimf(speed_error.universe, [-40, -40, -20])
speed_error['NS'] = fuzz.trimf(speed_error.universe, [-30, -15, 0])
speed_error['Z']  = fuzz.trimf(speed_error.universe, [-5, 0, 5])
speed_error['PS'] = fuzz.trimf(speed_error.universe, [0, 15, 30])
speed_error['PB'] = fuzz.trimf(speed_error.universe, [20, 40, 40])
#Error Rate
error_rate['NB'] = fuzz.trimf(error_rate.universe, [-10, -10, -5])
error_rate['NS'] = fuzz.trimf(error_rate.universe, [-8, -4, 0])
error_rate['Z']  = fuzz.trimf(error_rate.universe, [-1, 0, 1])
error_rate['PS'] = fuzz.trimf(error_rate.universe, [0, 4, 8])
error_rate['PB'] = fuzz.trimf(error_rate.universe, [5, 10, 10])
#Throttle Output
throttle['NB'] = fuzz.trimf(throttle.universe, [-100, -100, -50])
throttle['NS'] = fuzz.trimf(throttle.universe, [-80, -40, 0])
throttle['Z']  = fuzz.trimf(throttle.universe, [-10, 0, 10])
throttle['PS'] = fuzz.trimf(throttle.universe, [0, 40, 80])
throttle['PB'] = fuzz.trimf(throttle.universe, [50, 100, 100])
```


```python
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
        rule = ctrl.Rule(speed_error[e_label] & error_rate[de_label],
                         throttle[output_label])
        rules.append(rule)
```


```python
test_cases = [
    (0, 0),
    (2, 0),
    (-2, 0),
    (30, 0),
    (-30, 0),
    (20, 5),
    (-20, -5),
    (20, -5),
    (-20, 5),
    (5, 1),
    (-5, -1),
    (0, 5)
]

print("---- TEST RESULTS ----\n")

for i, (e, de) in enumerate(test_cases, start=1):
    sim.input['speed_error'] = e
    sim.input['error_rate'] = de
    sim.compute()
    
    output = sim.output['throttle']
    
    print(f"T{i:02d} | Error={e:>3}, Rate={de:>3} → Throttle={output:>7.2f}%")
```

    ---- TEST RESULTS ----
    
    T01 | Error=  0, Rate=  0 → Throttle=   0.00%
    T02 | Error=  2, Rate=  0 → Throttle=  19.17%
    T03 | Error= -2, Rate=  0 → Throttle= -19.17%
    T04 | Error= 30, Rate=  0 → Throttle=  65.00%
    T05 | Error=-30, Rate=  0 → Throttle= -65.00%
    T06 | Error= 20, Rate=  5 → Throttle=  61.11%
    T07 | Error=-20, Rate= -5 → Throttle= -61.11%
    T08 | Error= 20, Rate= -5 → Throttle=  -0.00%
    T09 | Error=-20, Rate=  5 → Throttle=  -0.00%
    T10 | Error=  5, Rate=  1 → Throttle=  53.06%
    T11 | Error= -5, Rate= -1 → Throttle= -53.06%
    T12 | Error=  0, Rate=  5 → Throttle=  61.11%
    


```python
errors = np.linspace(-40, 40, 20)
rate_fixed = 0

outputs = []

for e in errors:
    sim.input['speed_error'] = e
    sim.input['error_rate'] = rate_fixed
    sim.compute()
    outputs.append(sim.output['throttle'])

plt.plot(errors, outputs)
plt.xlabel("Speed Error")
plt.ylabel("Throttle")
plt.title("Throttle vs Error (Rate = 0)")
plt.grid()
plt.show()
```


    
![png](output_13_0.png)
    



```python
edge_cases = [
    (40, 10),    # extreme slow
    (-40, -10),  # extreme fast
    (40, -10),   # conflicting signals
    (-40, 10)
]

for e, de in edge_cases:
    sim.input['speed_error'] = e
    sim.input['error_rate'] = de
    sim.compute()
    
    print(f"Edge | Error={e}, Rate={de} → Throttle={sim.output['throttle']:.2f}%")
```

    Edge | Error=40, Rate=10 → Throttle=66.67%
    Edge | Error=-40, Rate=-10 → Throttle=-66.67%
    Edge | Error=40, Rate=-10 → Throttle=0.00%
    Edge | Error=-40, Rate=10 → Throttle=0.00%
    


```python
speed_error.view()
plt.title("Speed Error Membership Functions")

error_rate.view()
plt.title("Error Rate Membership Functions")

throttle.view()
plt.title("Throttle Membership Functions")

plt.show()
```


    
![png](output_15_0.png)
    



    
![png](output_15_1.png)
    



    
![png](output_15_2.png)
    



```python
from mpl_toolkits.mplot3d import Axes3D

e_range = np.linspace(-40, 40, 25)
de_range = np.linspace(-10, 10, 25)

X, Y = np.meshgrid(e_range, de_range)
Z = np.zeros_like(X)

for i in range(len(de_range)):
    for j in range(len(e_range)):
        sim.input['speed_error'] = X[i, j]
        sim.input['error_rate'] = Y[i, j]
        sim.compute()
        Z[i, j] = sim.output['throttle']

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, Z)

ax.set_xlabel('Speed Error')
ax.set_ylabel('Error Rate')
ax.set_zlabel('Throttle')

plt.title("Fuzzy Control Surface")
plt.show()
```


    
![png](output_16_0.png)
    



```python
error_vals = np.linspace(-40, 40, 50)
rate_fixed = 0

outputs = []

for e in error_vals:
    sim.input['speed_error'] = e
    sim.input['error_rate'] = rate_fixed
    sim.compute()
    outputs.append(sim.output['throttle'])

plt.plot(error_vals, outputs)
plt.xlabel("Speed Error")
plt.ylabel("Throttle")
plt.title("Throttle vs Speed Error (Rate = 0)")
plt.grid()

plt.show()
```


    
![png](output_17_0.png)
    



```python
rate_vals = np.linspace(-10, 10, 50)
error_fixed = 20

outputs = []

for de in rate_vals:
    sim.input['speed_error'] = error_fixed
    sim.input['error_rate'] = de
    sim.compute()
    outputs.append(sim.output['throttle'])

plt.plot(rate_vals, outputs)
plt.xlabel("Error Rate")
plt.ylabel("Throttle")
plt.title("Throttle vs Error Rate (Error = 20)")
plt.grid()

plt.show()
```


    
![png](output_18_0.png)
    



```python
plt.imshow(Z, extent=[-40,40,-10,10], origin='lower', aspect='auto')
plt.colorbar(label='Throttle')

plt.xlabel("Speed Error")
plt.ylabel("Error Rate")
plt.title("Throttle Heatmap")

plt.show()
```


    
![png](output_19_0.png)
    



```python

```
