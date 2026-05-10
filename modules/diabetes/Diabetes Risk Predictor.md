```python
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# =========================
# 1. Universe
# =========================
bmi = ctrl.Antecedent(np.arange(15, 46, 1), 'bmi')
glucose = ctrl.Antecedent(np.arange(70, 201, 1), 'glucose')
risk = ctrl.Consequent(np.arange(0, 101, 1), 'risk')

# =========================
# 2. Membership Functions
# =========================

# BMI (aligned with WHO)
bmi['low'] = fuzz.trapmf(bmi.universe, [15, 15, 17, 19])
bmi['normal'] = fuzz.trimf(bmi.universe, [18, 22, 25])
bmi['high'] = fuzz.trimf(bmi.universe, [24, 28, 32])
bmi['very_high'] = fuzz.trapmf(bmi.universe, [30, 35, 45, 45])

# Glucose (ADA)
glucose['normal'] = fuzz.trapmf(glucose.universe, [70, 70, 90, 100])
glucose['prediabetic'] = fuzz.trimf(glucose.universe, [95, 110, 125])
glucose['diabetic'] = fuzz.trapmf(glucose.universe, [120, 140, 200, 200])

# Risk
risk['low'] = fuzz.trimf(risk.universe, [0, 0, 30])
risk['medium'] = fuzz.trimf(risk.universe, [20, 40, 60])
risk['high'] = fuzz.trimf(risk.universe, [50, 70, 85])
risk['very_high'] = fuzz.trimf(risk.universe, [75, 100, 100])

# =========================
# 3. Rule Base (MEDICALLY MEANINGFUL)
# =========================

rules = [

    # Safe cases
    ctrl.Rule(bmi['normal'] & glucose['normal'], risk['low']),
    ctrl.Rule(bmi['low'] & glucose['normal'], risk['low']),

    # Mild risk
    ctrl.Rule(bmi['high'] & glucose['normal'], risk['medium']),
    ctrl.Rule(bmi['normal'] & glucose['prediabetic'], risk['medium']),

    # High risk
    ctrl.Rule(bmi['high'] & glucose['prediabetic'], risk['high']),
    ctrl.Rule(bmi['very_high'] & glucose['normal'], risk['high']),

    # Critical
    ctrl.Rule(glucose['diabetic'], risk['very_high']),
    ctrl.Rule(bmi['very_high'] & glucose['prediabetic'], risk['very_high']),
]

# =========================
# 4. System
# =========================
system = ctrl.ControlSystem(rules)
sim = ctrl.ControlSystemSimulation(system)

# =========================
# 5. Test Cases
# =========================

test_cases = [
    (22, 90),    # healthy
    (27, 95),    # overweight
    (30, 110),   # obese + prediabetic
    (35, 130),   # obese + diabetic
    (18, 140)    # low BMI but high glucose
]

print("\nDiabetes Risk Predictions:\n")

for b, g in test_cases:
    sim.input['bmi'] = b
    sim.input['glucose'] = g
    sim.compute()
    
    print(f"BMI={b}, Glucose={g} → Risk={sim.output['risk']:.2f}%")
    sim.reset()

# =========================
# 6. Plots
# =========================
bmi.view()
glucose.view()
risk.view()

# =========================
# 7. Surface Plot
# =========================

x, y = np.meshgrid(
    np.arange(15, 46, 1),
    np.arange(70, 201, 2)
)

z = np.zeros_like(x, dtype=float)

for i in range(len(x)):
    for j in range(len(x[0])):
        sim.input['bmi'] = x[i][j]
        sim.input['glucose'] = y[i][j]
        sim.compute()
        
        if 'risk' in sim.output:
            z[i][j] = sim.output['risk']
        else:
            z[i][j] = 0
        
        sim.reset()

from mpl_toolkits.mplot3d import Axes3D

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

ax.plot_surface(x, y, z)

ax.set_xlabel('BMI')
ax.set_ylabel('Glucose')
ax.set_zlabel('Risk (%)')

plt.show()
```

    
    Diabetes Risk Predictions:
    
    BMI=22, Glucose=90 → Risk=10.00%
    BMI=27, Glucose=95 → Risk=40.00%
    BMI=30, Glucose=110 → Risk=68.06%
    BMI=35, Glucose=130 → Risk=90.28%
    BMI=18, Glucose=140 → Risk=91.67%
    

    C:\Users\User\anaconda3\Lib\site-packages\skfuzzy\control\fuzzyvariable.py:125: UserWarning: FigureCanvasAgg is non-interactive, and thus cannot be shown
      fig.show()
    


    
![png](output_0_2.png)
    



    
![png](output_0_3.png)
    



    
![png](output_0_4.png)
    



    
![png](output_0_5.png)
    



```python
# =========================
# CUSTOM MEMBERSHIP PLOTS
# =========================

fig, axes = plt.subplots(3, 1, figsize=(8, 10))

# BMI
for label in bmi.terms:
    axes[0].plot(bmi.universe, bmi[label].mf, label=label)
axes[0].set_title("BMI Membership Functions")
axes[0].legend()

# Glucose
for label in glucose.terms:
    axes[1].plot(glucose.universe, glucose[label].mf, label=label)
axes[1].set_title("Glucose Membership Functions")
axes[1].legend()

# Risk
for label in risk.terms:
    axes[2].plot(risk.universe, risk[label].mf, label=label)
axes[2].set_title("Diabetes Risk Membership Functions")
axes[2].legend()

plt.tight_layout()
plt.show()
```

    The history saving thread hit an unexpected error (OperationalError('database or disk is full')).History will not be written to the database.
    


    
![png](output_1_1.png)
    



```python
# =========================
# RULE ACTIVATION EXAMPLE
# =========================

b_val = 30
g_val = 110

sim.input['bmi'] = b_val
sim.input['glucose'] = g_val
sim.compute()

risk.view(sim=sim)
plt.title(f"Rule Activation for BMI={b_val}, Glucose={g_val}")
plt.show()

sim.reset()
```


    
![png](output_2_0.png)
    



```python
# =========================
# HIGH-QUALITY SURFACE
# =========================

x_vals = np.linspace(15, 45, 50)
y_vals = np.linspace(70, 200, 50)

x, y = np.meshgrid(x_vals, y_vals)
z = np.zeros_like(x)

for i in range(len(x)):
    for j in range(len(x[0])):
        sim.input['bmi'] = x[i][j]
        sim.input['glucose'] = y[i][j]
        sim.compute()
        
        z[i][j] = sim.output.get('risk', 0)
        sim.reset()

fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection='3d')

surf = ax.plot_surface(x, y, z)

ax.set_xlabel('BMI')
ax.set_ylabel('Glucose')
ax.set_zlabel('Risk (%)')
ax.set_title("Diabetes Risk Surface")

plt.show()
```


    
![png](output_3_0.png)
    



```python
# =========================
# BMI vs Risk
# =========================

bmi_range = np.linspace(15, 45, 100)
risk_values = []

fixed_glucose = 110

for b in bmi_range:
    sim.input['bmi'] = b
    sim.input['glucose'] = fixed_glucose
    sim.compute()
    
    risk_values.append(sim.output.get('risk', 0))
    sim.reset()

plt.figure()
plt.plot(bmi_range, risk_values)
plt.xlabel("BMI")
plt.ylabel("Risk (%)")
plt.title("Risk vs BMI (Glucose = 110 mg/dL)")
plt.show()
```


    
![png](output_4_0.png)
    



```python
# =========================
# Glucose vs Risk
# =========================

glucose_range = np.linspace(70, 200, 100)
risk_values = []

fixed_bmi = 28

for g in glucose_range:
    sim.input['bmi'] = fixed_bmi
    sim.input['glucose'] = g
    sim.compute()
    
    risk_values.append(sim.output.get('risk', 0))
    sim.reset()

plt.figure()
plt.plot(glucose_range, risk_values)
plt.xlabel("Glucose (mg/dL)")
plt.ylabel("Risk (%)")
plt.title("Risk vs Glucose (BMI = 28)")
plt.show()
```


    
![png](output_5_0.png)
    



```python
plt.figure(figsize=(8,6))
cp = plt.contourf(x, y, z, levels=20)
plt.xlabel("BMI")
plt.ylabel("Glucose")
plt.title("Risk Contour Map")
plt.colorbar(cp)
plt.show()
```


    
![png](output_6_0.png)
    



```python

```
