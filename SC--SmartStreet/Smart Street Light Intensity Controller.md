```python
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# Optional: improve plot visuals
plt.rcParams['figure.figsize'] = (8, 5)
plt.rcParams['font.size'] = 11
```


```python
def build_fis():
    """
    Builds and returns a Fuzzy Inference System for smart street lighting.

    Returns:
        sim (ControlSystemSimulation): Ready-to-use simulation object
        variables (dict): Contains fuzzy variables for visualization
    """

    # ==============================
    # 1. DEFINE UNIVERSE
    # ==============================
    ambient = ctrl.Antecedent(np.arange(0, 1001, 1), 'ambient')
    traffic = ctrl.Antecedent(np.arange(0, 11, 1), 'traffic')
    intensity = ctrl.Consequent(np.arange(0, 101, 1), 'intensity')

    # ==============================
    # 2. MEMBERSHIP FUNCTIONS
    # ==============================

    # --- Ambient Light (lux) ---
    # TrapMF used to model sensor saturation regions
    ambient['dark'] = fuzz.trapmf(ambient.universe, [0, 0, 100, 300])
    ambient['dim'] = fuzz.trimf(ambient.universe, [200, 400, 600])
    ambient['bright'] = fuzz.trapmf(ambient.universe, [500, 700, 1000, 1000])

    # --- Traffic Level ---
    traffic['low'] = fuzz.trimf(traffic.universe, [0, 0, 4])
    traffic['medium'] = fuzz.trimf(traffic.universe, [3, 5, 7])
    traffic['high'] = fuzz.trimf(traffic.universe, [6, 10, 10])

    # --- Light Intensity ---
    intensity['low'] = fuzz.trimf(intensity.universe, [0, 0, 30])
    intensity['medium'] = fuzz.trimf(intensity.universe, [20, 50, 70])
    intensity['high'] = fuzz.trimf(intensity.universe, [60, 100, 100])

    # ==============================
    # 3. RULE BASE
    # ==============================

    rules = [

        # 🌞 Bright condition → lights should be LOW regardless of traffic
        ctrl.Rule(ambient['bright'] & traffic['low'], intensity['low']),
        ctrl.Rule(ambient['bright'] & traffic['medium'], intensity['low']),
        ctrl.Rule(ambient['bright'] & traffic['high'], intensity['low']),

        # 🌆 Dim condition → traffic influences output
        ctrl.Rule(ambient['dim'] & traffic['low'], intensity['low']),
        ctrl.Rule(ambient['dim'] & traffic['medium'], intensity['medium']),
        ctrl.Rule(ambient['dim'] & traffic['high'], intensity['high']),

        # 🌙 Dark condition → higher safety requirement
        ctrl.Rule(ambient['dark'] & traffic['low'], intensity['medium']),
        ctrl.Rule(ambient['dark'] & traffic['medium'], intensity['high']),
        ctrl.Rule(ambient['dark'] & traffic['high'], intensity['high']),
    ]

    # ==============================
    # 4. BUILD CONTROL SYSTEM
    # ==============================
    system = ctrl.ControlSystem(rules)
    sim = ctrl.ControlSystemSimulation(system)

    return sim, {'ambient': ambient, 'traffic': traffic, 'intensity': intensity}
```


```python
def compute_intensity(sim, ambient_val, traffic_val, verbose=True):
    """
    Computes light intensity for given inputs.

    Args:
        sim : ControlSystemSimulation
        ambient_val (float): ambient light in lux
        traffic_val (float): traffic level (0–10)
        verbose (bool): print output

    Returns:
        float: intensity (%)
    """

    try:
        sim.input['ambient'] = ambient_val
        sim.input['traffic'] = traffic_val

        sim.compute()

        output = sim.output.get('intensity', 0)

        if verbose:
            print(f"[INPUT] Ambient={ambient_val}, Traffic={traffic_val}")
            print(f"[OUTPUT] Intensity={output:.2f}%\n")

        return output

    except Exception as e:
        print("Error during computation:", e)
        return None

    finally:
        sim.reset()  # critical for safe reuse
```


```python
sim, vars_dict = build_fis()
```


```python
test_cases = [
    (950, 9),   # Very bright → should be LOW
    (600, 7),   # Dim + high traffic → HIGH
    (300, 5),   # Dim + medium → MEDIUM
    (100, 2),   # Dark + low → MEDIUM
    (50, 10),   # Dark + high → HIGH
]

for a, t in test_cases:
    compute_intensity(sim, a, t)
```

    [INPUT] Ambient=950, Traffic=9
    [OUTPUT] Intensity=10.50%
    
    [INPUT] Ambient=600, Traffic=7
    [OUTPUT] Intensity=13.21%
    
    [INPUT] Ambient=300, Traffic=5
    [OUTPUT] Intensity=46.11%
    
    [INPUT] Ambient=100, Traffic=2
    [OUTPUT] Intensity=46.11%
    
    [INPUT] Ambient=50, Traffic=10
    [OUTPUT] Intensity=86.67%
    
    


```python
vars_dict['ambient'].view()
vars_dict['traffic'].view()
vars_dict['intensity'].view()
plt.show()
```


    
![png](output_5_0.png)
    



    
![png](output_5_1.png)
    



    
![png](output_5_2.png)
    



```python
def plot_control_surface(sim):
    x = np.arange(0, 1001, 50)
    y = np.arange(0, 11, 1)

    X, Y = np.meshgrid(x, y)
    Z = np.zeros_like(X, dtype=float)

    for i in range(len(x)):
        for j in range(len(y)):
            sim.input['ambient'] = X[j, i]
            sim.input['traffic'] = Y[j, i]

            try:
                sim.compute()
                Z[j, i] = sim.output.get('intensity', 0)
            except:
                Z[j, i] = 0

            sim.reset()

    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')
    ax.plot_surface(X, Y, Z)

    ax.set_xlabel('Ambient Light (lux)')
    ax.set_ylabel('Traffic')
    ax.set_zlabel('Intensity (%)')
    ax.set_title("Fuzzy Control Surface")

    plt.show()

plot_control_surface(sim)
```


    
![png](output_6_0.png)
    



```python
def plot_sensitivity(sim):
    ambient_range = np.arange(0, 1001, 10)
    outputs_low = []
    outputs_high = []

    for a in ambient_range:

        # Low traffic
        outputs_low.append(compute_intensity(sim, a, 2, verbose=False))

        # High traffic
        outputs_high.append(compute_intensity(sim, a, 9, verbose=False))

    plt.plot(ambient_range, outputs_low, label="Traffic = Low")
    plt.plot(ambient_range, outputs_high, label="Traffic = High")

    plt.xlabel("Ambient Light (lux)")
    plt.ylabel("Intensity (%)")
    plt.title("Sensitivity Analysis")
    plt.legend()
    plt.grid()

    plt.show()

plot_sensitivity(sim)
```


    
![png](output_7_0.png)
    



```python
# Visualize one rule firing (example)
sim.input['ambient'] = 300
sim.input['traffic'] = 7
sim.compute()

vars_dict['intensity'].view(sim=sim)
plt.show()

sim.reset()
```


    
![png](output_8_0.png)
    



```python
def plot_heatmap(sim):
    ambient_vals = np.arange(0, 1001, 20)
    traffic_vals = np.arange(0, 11, 1)

    Z = np.zeros((len(traffic_vals), len(ambient_vals)))

    for i, a in enumerate(ambient_vals):
        for j, t in enumerate(traffic_vals):
            sim.input['ambient'] = a
            sim.input['traffic'] = t
            
            sim.compute()
            Z[j, i] = sim.output.get('intensity', 0)
            sim.reset()

    plt.imshow(Z, aspect='auto', origin='lower',
               extent=[0, 1000, 0, 10])

    plt.colorbar(label='Intensity (%)')
    plt.xlabel("Ambient Light (lux)")
    plt.ylabel("Traffic Level")
    plt.title("Heatmap of Light Intensity")

    plt.show()

plot_heatmap(sim)
```


    
![png](output_9_0.png)
    



```python
def plot_cross_sections(sim):
    ambient_range = np.arange(0, 1001, 10)

    traffic_levels = [2, 5, 9]  # low, medium, high

    for t in traffic_levels:
        outputs = []
        for a in ambient_range:
            outputs.append(compute_intensity(sim, a, t, verbose=False))

        plt.plot(ambient_range, outputs, label=f"Traffic={t}")

    plt.xlabel("Ambient Light (lux)")
    plt.ylabel("Intensity (%)")
    plt.title("Cross Section: Ambient vs Intensity")
    plt.legend()
    plt.grid()

    plt.show()

plot_cross_sections(sim)
```


    
![png](output_10_0.png)
    



```python
def plot_traffic_effect(sim):
    traffic_range = np.arange(0, 11, 1)

    ambient_levels = [100, 400, 900]  # dark, dim, bright

    for a in ambient_levels:
        outputs = []
        for t in traffic_range:
            outputs.append(compute_intensity(sim, a, t, verbose=False))

        plt.plot(traffic_range, outputs, label=f"Ambient={a}")

    plt.xlabel("Traffic Level")
    plt.ylabel("Intensity (%)")
    plt.title("Traffic Influence at Different Ambient Levels")
    plt.legend()
    plt.grid()

    plt.show()

plot_traffic_effect(sim)
```


    
![png](output_11_0.png)
    



```python
def plot_rule_activation(sim, vars_dict):
    a = 300   # example input
    t = 7

    sim.input['ambient'] = a
    sim.input['traffic'] = t
    sim.compute()

    vars_dict['ambient'].view(sim=sim)
    vars_dict['traffic'].view(sim=sim)
    vars_dict['intensity'].view(sim=sim)

    plt.show()
    sim.reset()

plot_rule_activation(sim, vars_dict)
```


    
![png](output_12_0.png)
    



    
![png](output_12_1.png)
    



    
![png](output_12_2.png)
    



```python
def plot_output_distribution(sim):
    outputs = []

    for _ in range(200):
        a = np.random.uniform(0, 1000)
        t = np.random.uniform(0, 10)

        outputs.append(compute_intensity(sim, a, t, verbose=False))

    plt.hist(outputs, bins=20)
    plt.xlabel("Intensity (%)")
    plt.ylabel("Frequency")
    plt.title("Output Distribution Histogram")

    plt.show()

plot_output_distribution(sim)
```


    
![png](output_13_0.png)
    



```python
def plot_smoothness(sim):
    ambient_range = np.arange(0, 1001, 5)
    outputs = []

    for a in ambient_range:
        outputs.append(compute_intensity(sim, a, 5, verbose=False))

    gradients = np.gradient(outputs)

    plt.plot(ambient_range, gradients)
    plt.xlabel("Ambient Light")
    plt.ylabel("Rate of Change")
    plt.title("Smoothness / Gradient Analysis")
    plt.grid()

    plt.show()

plot_smoothness(sim)
```


    
![png](output_14_0.png)
    



```python
def plot_contour(sim):
    ambient_vals = np.arange(0, 1001, 50)
    traffic_vals = np.arange(0, 11, 1)

    X, Y = np.meshgrid(ambient_vals, traffic_vals)
    Z = np.zeros_like(X, dtype=float)

    for i in range(len(ambient_vals)):
        for j in range(len(traffic_vals)):
            sim.input['ambient'] = X[j, i]
            sim.input['traffic'] = Y[j, i]
            sim.compute()

            Z[j, i] = sim.output.get('intensity', 0)
            sim.reset()

    plt.contourf(X, Y, Z, levels=20)
    plt.colorbar(label="Intensity (%)")

    plt.xlabel("Ambient Light")
    plt.ylabel("Traffic")
    plt.title("Contour Map of Control Surface")

    plt.show()

plot_contour(sim)
```


    
![png](output_15_0.png)
    



```python

```
