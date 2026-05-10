/**
 * Diabetes Risk Predictor - Fuzzy Logic Engine
 * Ports Scikit-Fuzzy (Python) logic to JavaScript
 */

class FuzzySet {
    constructor(universe, name) {
        this.universe = universe;
        this.name = name;
        this.terms = {};
    }

    trimf(name, abc) {
        const [a, b, c] = abc;
        this.terms[name] = (x) => {
            if (x <= a || x >= c) return 0;
            if (x === b) return 1;
            if (x > a && x < b) return (x - a) / (b - a);
            if (x > b && x < c) return (c - x) / (c - b);
            return 0;
        };
    }

    trapmf(name, abcd) {
        const [a, b, c, d] = abcd;
        this.terms[name] = (x) => {
            if (x <= a || x >= d) return 0;
            if (x >= b && x <= c) return 1;
            if (x > a && x < b) return (x - a) / (b - a);
            if (x > c && x < d) return (d - x) / (d - c);
            return 0;
        };
    }

    membership(x) {
        const result = {};
        for (const term in this.terms) {
            result[term] = this.terms[term](x);
        }
        return result;
    }
}

// Global Variables
let bmiSet, glucoseSet, riskSet, mainChart;

function initFuzzyLogic() {
    // 1. Universe & Membership Definitions
    bmiSet = new FuzzySet(Array.from({length: 31}, (_, i) => 15 + i), 'bmi');
    bmiSet.trapmf('low', [15, 15, 17, 19]);
    bmiSet.trimf('normal', [18, 22, 25]);
    bmiSet.trimf('high', [24, 28, 32]);
    bmiSet.trapmf('very_high', [30, 35, 45, 45]);

    glucoseSet = new FuzzySet(Array.from({length: 131}, (_, i) => 70 + i), 'glucose');
    glucoseSet.trapmf('normal', [70, 70, 90, 100]);
    glucoseSet.trimf('prediabetic', [95, 110, 125]);
    glucoseSet.trapmf('diabetic', [120, 140, 200, 200]);

    riskSet = new FuzzySet(Array.from({length: 101}, (_, i) => i), 'risk');
    riskSet.trimf('low', [0, 0, 30]);
    riskSet.trimf('medium', [20, 40, 60]);
    riskSet.trimf('high', [50, 70, 85]);
    riskSet.trimf('very_high', [75, 100, 100]);
}

// 2. Inference Engine
function calculateRisk(bmiVal, glucoseVal) {
    if (!bmiSet || !glucoseSet || !riskSet) return 0;

    const bmiM = bmiSet.membership(bmiVal);
    const glucoseM = glucoseSet.membership(glucoseVal);

    // Rule Base Logic
    const ruleActivations = {
        low: Math.max(
            Math.min(bmiM.normal, glucoseM.normal),
            Math.min(bmiM.low, glucoseM.normal)
        ),
        medium: Math.max(
            Math.min(bmiM.high, glucoseM.normal),
            Math.min(bmiM.normal, glucoseM.prediabetic)
        ),
        high: Math.max(
            Math.min(bmiM.high, glucoseM.prediabetic),
            Math.min(bmiM.very_high, glucoseM.normal)
        ),
        very_high: Math.max(
            glucoseM.diabetic,
            Math.min(bmiM.very_high, glucoseM.prediabetic)
        )
    };

    // Defuzzification using Centroid Method
    let numerator = 0;
    let denominator = 0;

    for (let r = 0; r <= 100; r += 0.5) {
        const mLow = Math.min(ruleActivations.low, riskSet.terms['low'](r));
        const mMedium = Math.min(ruleActivations.medium, riskSet.terms['medium'](r));
        const mHigh = Math.min(ruleActivations.high, riskSet.terms['high'](r));
        const mVeryHigh = Math.min(ruleActivations.very_high, riskSet.terms['very_high'](r));

        const aggregateM = Math.max(mLow, mMedium, mHigh, mVeryHigh);

        numerator += r * aggregateM;
        denominator += aggregateM;
    }

    if (denominator === 0) return 0;
    return numerator / denominator;
}

// UI Interaction Logic
function updateUI() {
    const bmiInput = document.getElementById('bmi-input');
    const glucoseInput = document.getElementById('glucose-input');
    
    if (!bmiInput || !glucoseInput) return;

    const bmi = parseFloat(bmiInput.value);
    const glucose = parseFloat(glucoseInput.value);

    document.getElementById('bmi-val').innerText = bmi;
    document.getElementById('glucose-val').innerText = glucose;

    const risk = calculateRisk(bmi, glucose);
    
    const riskElem = document.getElementById('risk-value');
    const labelElem = document.getElementById('risk-label');
    
    riskElem.innerText = risk.toFixed(1) + '%';
    
    let color = 'var(--success)';
    let label = 'Low Risk';
    
    if (risk > 75) {
        color = 'var(--danger)';
        label = 'Critical Risk';
    } else if (risk > 50) {
        color = 'var(--warning)';
        label = 'High Risk';
    } else if (risk > 25) {
        color = '#facc15';
        label = 'Moderate Risk';
    }
    
    riskElem.style.color = color;
    labelElem.style.color = color;
    labelElem.innerText = label;

    document.querySelector('.risk-gauge').style.setProperty('--percentage', risk);
}

// Chart.js integration
function initCharts() {
    const canvas = document.getElementById('membershipChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    
    const riskUniverse = Array.from({length: 101}, (_, i) => i);
    
    mainChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: riskUniverse,
            datasets: [
                {
                    label: 'Low',
                    data: riskUniverse.map(r => riskSet.terms.low(r)),
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    fill: true,
                    tension: 0.1
                },
                {
                    label: 'Medium',
                    data: riskUniverse.map(r => riskSet.terms.medium(r)),
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    fill: true,
                    tension: 0.1
                },
                {
                    label: 'High',
                    data: riskUniverse.map(r => riskSet.terms.high(r)),
                    borderColor: '#ef4444',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    fill: true,
                    tension: 0.1
                },
                {
                    label: 'Very High',
                    data: riskUniverse.map(r => riskSet.terms.very_high(r)),
                    borderColor: '#9333ea',
                    backgroundColor: 'rgba(147, 51, 234, 0.1)',
                    fill: true,
                    tension: 0.1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: '#94a3b8' } },
                title: { display: true, text: 'Risk Membership Sets', color: '#f8fafc' }
            },
            scales: {
                y: { min: 0, max: 1, grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' } },
                x: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' } }
            }
        }
    });
}

function runVerification() {
    const tests = [
        {b: 22, g: 90, expected: 10.00},
        {b: 27, g: 95, expected: 40.00},
        {b: 30, g: 110, expected: 68.06},
        {b: 35, g: 130, expected: 90.28},
        {b: 18, g: 140, expected: 91.67}
    ];

    console.log("%c--- Fuzzy Logic Verification ---", "color: #00f2ff; font-weight: bold;");
    tests.forEach(t => {
        const result = calculateRisk(t.b, t.g);
        const diff = Math.abs(result - t.expected);
        console.log(`BMI=${t.b}, Glu=${t.g} | Got: ${result.toFixed(2)}% | Expected: ${t.expected}% | Diff: ${diff.toFixed(4)}`);
    });
}

window.addEventListener('DOMContentLoaded', () => {
    initFuzzyLogic();
    initCharts();
    updateUI();
    runVerification();
});
