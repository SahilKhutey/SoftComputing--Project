```python
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# ==============================
# 1. DEFINE VARIABLES
# ==============================

temperature = ctrl.Antecedent(np.arange(0, 41, 1), 'temperature')
comfort = ctrl.Antecedent(np.arange(1, 11, 1), 'comfort')
fan_speed = ctrl.Consequent(np.arange(0, 101, 1), 'fan_speed')

# ==============================
# 2. MEMBERSHIP FUNCTIONS
# ==============================

# Temperature
temperature['cold'] = fuzz.trimf(temperature.universe, [0, 0, 20])
temperature['moderate'] = fuzz.trimf(temperature.universe, [15, 25, 35])
temperature['hot'] = fuzz.trimf(temperature.universe, [30, 40, 40])

# Comfort Level
comfort['low'] = fuzz.trimf(comfort.universe, [1, 1, 4])
comfort['medium'] = fuzz.trimf(comfort.universe, [3, 5, 7])
comfort['high'] = fuzz.trimf(comfort.universe, [6, 10, 10])

# Fan Speed
fan_speed['slow'] = fuzz.trimf(fan_speed.universe, [0, 0, 40])
fan_speed['medium'] = fuzz.trimf(fan_speed.universe, [30, 50, 70])
fan_speed['fast'] = fuzz.trimf(fan_speed.universe, [60, 100, 100])

# ==============================
# 3. RULE BASE (≥5 rules)
# ==============================

rules = [
    ctrl.Rule(temperature['cold'], fan_speed['slow']),
    ctrl.Rule(temperature['moderate'] & comfort['low'], fan_speed['slow']),
    ctrl.Rule(temperature['moderate'] & comfort['medium'], fan_speed['medium']),
    ctrl.Rule(temperature['moderate'] & comfort['high'], fan_speed['fast']),
    ctrl.Rule(temperature['hot'] & comfort['low'], fan_speed['medium']),
    ctrl.Rule(temperature['hot'] & comfort['high'], fan_speed['fast']),
]

# ==============================
# 4. CONTROL SYSTEM
# ==============================

system = ctrl.ControlSystem(rules)
sim = ctrl.ControlSystemSimulation(system)

# ==============================
# 5. TEST CASES
# ==============================

test_cases = [
    (15, 3),
    (22, 5),
    (28, 8),
    (35, 4),
    (38, 9)
]

print("\n=== TEST RESULTS ===")
for t, c in test_cases:
    sim.input['temperature'] = t
    sim.input['comfort'] = c
    sim.compute()
       if 'fan_speed' in sim.output:
    print(f"Temp={t}°C, Comfort={c} → Fan Speed={sim.output['fan_speed']:.2f}%")
        else:
    print(f"⚠️ No output for Temp={t}, Comfort={c}")

# ==============================
# 6. MEMBERSHIP PLOTS
# ==============================

temperature.view()
comfort.view()
fan_speed.view()

# ==============================
# 7. OUTPUT SURFACE
# ==============================

x = np.arange(0, 41, 2)
y = np.arange(1, 11, 1)
X, Y = np.meshgrid(x, y)
Z = np.zeros_like(X, dtype=float)

for i in range(len(x)):
    for j in range(len(y)):
        sim.input['temperature'] = X[j, i]
        sim.input['comfort'] = Y[j, i]
        sim.compute()
        Z[j, i] = sim.output['fan_speed']
        sim.reset()

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, Z)

ax.set_xlabel('Temperature')
ax.set_ylabel('Comfort')
ax.set_zlabel('Fan Speed')

plt.title("Fan Speed Control Surface")
plt.show()

# ==============================
# 8. INPUT vs OUTPUT GRAPH
# ==============================

temps = np.arange(0, 41, 1)
outputs = []

for t in temps:
    sim.input['temperature'] = t
    sim.input['comfort'] = 7  # fixed comfort
    sim.compute()
    outputs.append(sim.output['fan_speed'])
    sim.reset()

plt.plot(temps, outputs)
plt.xlabel("Temperature")
plt.ylabel("Fan Speed")
plt.title("Fan Speed vs Temperature (Comfort=7)")
plt.show()
```


      Cell In[4], line 70
        if 'fan_speed' in sim.output:
        ^
    IndentationError: unexpected indent
    



```python
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# ==============================
# 1. VARIABLES
# ==============================

temperature = ctrl.Antecedent(np.arange(0, 41, 0.5), 'temperature')
comfort = ctrl.Antecedent(np.arange(1, 11, 0.5), 'comfort')
fan_speed = ctrl.Consequent(np.arange(0, 101, 1), 'fan_speed')

# ==============================
# 2. HYBRID MEMBERSHIP FUNCTIONS
# ==============================

# Temperature (Gaussian for smooth perception)
temperature['cold'] = fuzz.gaussmf(temperature.universe, 10, 5)
temperature['moderate'] = fuzz.gaussmf(temperature.universe, 25, 5)
temperature['hot'] = fuzz.gaussmf(temperature.universe, 35, 4)

# Comfort (Trapezoidal for stability zones)
comfort['low'] = fuzz.trapmf(comfort.universe, [1, 1, 3, 5])
comfort['medium'] = fuzz.trapmf(comfort.universe, [3, 5, 6, 8])
comfort['high'] = fuzz.trapmf(comfort.universe, [6, 8, 10, 10])

# Fan Speed (Hybrid)
fan_speed['slow'] = fuzz.trimf(fan_speed.universe, [0, 0, 40])
fan_speed['medium'] = fuzz.gaussmf(fan_speed.universe, 50, 15)
fan_speed['fast'] = fuzz.trimf(fan_speed.universe, [60, 100, 100])

# ==============================
# 3. ADVANCED RULE BASE (8 RULES)
# ==============================

rules = [
    ctrl.Rule(temperature['cold'], fan_speed['slow']),
    ctrl.Rule(temperature['moderate'] & comfort['low'], fan_speed['slow']),
    ctrl.Rule(temperature['moderate'] & comfort['medium'], fan_speed['medium']),
    ctrl.Rule(temperature['moderate'] & comfort['high'], fan_speed['fast']),
    ctrl.Rule(temperature['hot'] & comfort['low'], fan_speed['medium']),
    ctrl.Rule(temperature['hot'] & comfort['medium'], fan_speed['fast']),
    ctrl.Rule(temperature['hot'] & comfort['high'], fan_speed['fast']),
    ctrl.Rule(temperature['cold'] & comfort['high'], fan_speed['medium']),
]

system = ctrl.ControlSystem(rules)
sim = ctrl.ControlSystemSimulation(system)

# ==============================
# 4. HIGH-DENSITY CONTROL SURFACE
# ==============================

temp_range = np.arange(0, 41, 0.5)
comfort_range = np.arange(1, 11, 0.5)

X, Y = np.meshgrid(temp_range, comfort_range)
Z = np.zeros_like(X)

for i in range(len(temp_range)):
    for j in range(len(comfort_range)):
        sim.input['temperature'] = X[j, i]
        sim.input['comfort'] = Y[j, i]
        sim.compute()
        Z[j, i] = sim.output['fan_speed']
        sim.reset()

# ==============================
# 5. 3D SURFACE PLOT
# ==============================

fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, Z)

ax.set_xlabel('Temperature')
ax.set_ylabel('Comfort')
ax.set_zlabel('Fan Speed')
plt.title("High-Resolution Control Surface")
plt.show()

# ==============================
# 6. CONTOUR PLOT (VERY IMPORTANT)
# ==============================

plt.figure(figsize=(8,6))
cp = plt.contourf(X, Y, Z, 20)
plt.colorbar(cp)

plt.xlabel("Temperature")
plt.ylabel("Comfort")
plt.title("Fan Speed Contour Map")
plt.show()

# ==============================
# 7. HEATMAP STYLE
# ==============================

plt.figure(figsize=(8,6))
plt.imshow(Z, extent=[0,40,1,10], origin='lower', aspect='auto')
plt.colorbar()

plt.xlabel("Temperature")
plt.ylabel("Comfort")
plt.title("Heatmap of Fan Speed")
plt.show()

# ==============================
# 8. SENSITIVITY ANALYSIS
# ==============================

temps = np.arange(0, 41, 1)
outputs_low = []
outputs_high = []

for t in temps:
    # Low comfort
    sim.input['temperature'] = t
    sim.input['comfort'] = 3
    sim.compute()
    outputs_low.append(sim.output['fan_speed'])
    sim.reset()

    # High comfort
    sim.input['temperature'] = t
    sim.input['comfort'] = 9
    sim.compute()
    outputs_high.append(sim.output['fan_speed'])
    sim.reset()

plt.plot(temps, outputs_low, label="Comfort=3")
plt.plot(temps, outputs_high, label="Comfort=9")

plt.legend()
plt.xlabel("Temperature")
plt.ylabel("Fan Speed")
plt.title("Sensitivity Analysis")
plt.show()

# ==============================
# 9. RULE ACTIVATION VISUALIZATION
# ==============================

# Example point
sim.input['temperature'] = 30
sim.input['comfort'] = 8
sim.compute()

fan_speed.view(sim=sim)
plt.show()
```

    The history saving thread hit an unexpected error (OperationalError('database or disk is full')).History will not be written to the database.
    


    
![png](output_1_1.png)
    



    
![png](output_1_2.png)
    



    
![png](output_1_3.png)
    



    
![png](output_1_4.png)
    


    C:\Users\User\anaconda3\Lib\site-packages\skfuzzy\control\fuzzyvariable.py:125: UserWarning: FigureCanvasAgg is non-interactive, and thus cannot be shown
      fig.show()
    


    
![png](output_1_6.png)
    



```python

```
