document.addEventListener('DOMContentLoaded', () => {
    const imdbSlider = document.getElementById('imdb-slider');
    const genreSlider = document.getElementById('genre-slider');
    const imdbValDisplay = document.getElementById('imdb-val');
    const genreValDisplay = document.getElementById('genre-val');
    const enjoymentScore = document.getElementById('enjoyment-score');
    const progressPath = document.getElementById('progress-path');
    const recommendationText = document.getElementById('recommendation-text');

    const updateDisplay = () => {
        imdbValDisplay.textContent = parseFloat(imdbSlider.value).toFixed(1);
        genreValDisplay.textContent = parseFloat(genreSlider.value).toFixed(1);
    };

    const fetchPrediction = async () => {
        try {
            const response = await fetch('/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    imdb: imdbSlider.value,
                    genre: genreSlider.value
                }),
            });

            const data = await response.json();
            if (data.status === 'success') {
                updateUI(data.enjoyment);
            }
        } catch (error) {
            console.error('Error fetching prediction:', error);
        }
    };

    const updateUI = (score) => {
        // Update score text
        enjoymentScore.textContent = `${Math.round(score)}%`;

        // Update circular progress
        // stroke-dasharray is "percent, 100"
        progressPath.setAttribute('stroke-dasharray', `${score}, 100`);

        // Dynamic color based on score
        let color = '#ff4757'; // Default red
        if (score > 70) color = '#2ed573'; // Green
        else if (score > 40) color = '#ffa502'; // Orange
        
        progressPath.style.stroke = color;
        progressPath.style.filter = `drop-shadow(0 0 8px ${color})`;

        // Update recommendation text
        if (score > 80) {
            recommendationText.textContent = "Must Watch! You'll love it.";
        } else if (score > 60) {
            recommendationText.textContent = "Great choice for tonight.";
        } else if (score > 40) {
            recommendationText.textContent = "Worth a try if you're bored.";
        } else {
            recommendationText.textContent = "Probably not for you.";
        }
    };

    // Listeners
    imdbSlider.addEventListener('input', () => {
        updateDisplay();
        fetchPrediction();
    });

    genreSlider.addEventListener('input', () => {
        updateDisplay();
        fetchPrediction();
    });

    // Initial load
    updateDisplay();
    fetchPrediction();
});
