document.addEventListener('DOMContentLoaded', () => {
    const ambientSlider = document.getElementById('ambient-slider');
    const trafficSlider = document.getElementById('traffic-slider');
    const ambientVal = document.getElementById('ambient-val');
    const trafficVal = document.getElementById('traffic-val');
    
    const intensityPct = document.getElementById('intensity-pct');
    const statusLabel = document.getElementById('status-label');
    const gaugeFill = document.getElementById('gauge-fill');
    
    const powerMode = document.getElementById('power-mode');
    const safetyIndex = document.getElementById('safety-index');

    // Gauge constants
    const MAX_DASH_ARRAY = 188.5;

    function updateGauge(percentage) {
        // percentage is 0-100
        // dashoffset = MAX - (percentage/100 * MAX)
        const offset = MAX_DASH_ARRAY - (percentage / 100 * MAX_DASH_ARRAY);
        gaugeFill.style.strokeDashoffset = offset;
        
        // Dynamic color
        if (percentage > 70) {
            gaugeFill.style.stroke = '#ef4444'; // Red for high intensity
        } else if (percentage > 40) {
            gaugeFill.style.stroke = '#fbbf24'; // Amber for medium
        } else {
            gaugeFill.style.stroke = '#10b981'; // Green for eco/low
        }
    }

    async function fetchPrediction() {
        const ambient = ambientSlider.value;
        const traffic = trafficSlider.value;

        // Update UI badges immediately
        ambientVal.textContent = ambient;
        trafficVal.textContent = traffic;

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ ambient: parseInt(ambient), traffic: parseInt(traffic) }),
            });

            const data = await response.json();

            // Update Results
            intensityPct.textContent = data.intensity.toFixed(2);
            statusLabel.textContent = data.status;
            updateGauge(data.intensity);

            // Update stats
            if (data.intensity < 40) {
                powerMode.textContent = 'Ultra Eco';
                powerMode.style.color = '#10b981';
            } else if (data.intensity < 70) {
                powerMode.textContent = 'Balanced';
                powerMode.style.color = '#fbbf24';
            } else {
                powerMode.textContent = 'Performance';
                powerMode.style.color = '#ef4444';
            }

            // Safety Index Logic (Simplified)
            if (parseInt(ambient) < 300 && data.intensity < 40) {
                safetyIndex.textContent = 'Moderate';
                safetyIndex.style.color = '#fbbf24';
            } else {
                safetyIndex.textContent = 'Maximum';
                safetyIndex.style.color = '#10b981';
            }

        } catch (error) {
            console.error('Prediction error:', error);
        }
    }

    // Event listeners
    ambientSlider.addEventListener('input', fetchPrediction);
    trafficSlider.addEventListener('input', fetchPrediction);

    // Initial load
    fetchPrediction();
});
