document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('generatorForm');
    const playerSection = document.getElementById('playerSection');
    const playPauseBtn = document.getElementById('playPauseBtn');
    const playIcon = document.getElementById('playIcon');
    const pauseIcon = document.getElementById('pauseIcon');
    const volumeSlider = document.getElementById('volumeSlider');
    const progressBar = document.getElementById('progressBar');
    const seekBar = document.getElementById('seekBar');
    const currentTimeSpan = document.getElementById('currentTime');
    const durationSpan = document.getElementById('duration');
    const tempoSlider = document.getElementById('tempoSlider');
    const tempoValue = document.getElementById('tempoValue');
    const durationSelect = document.getElementById('durationSelect');
    const downloadBtn = document.getElementById('downloadBtn');
    const errorMessage = document.getElementById('errorMessage');

    let audio = new Audio();
    let isPlaying = false;

    // Audio player controls
    playPauseBtn.addEventListener('click', togglePlay);
    volumeSlider.addEventListener('input', updateVolume);
    seekBar.addEventListener('input', seekTo);
    audio.addEventListener('timeupdate', updateProgress);
    audio.addEventListener('loadedmetadata', updateDuration);

    // Theme selection visual feedback
    const themeOptions = document.querySelectorAll('.theme-radio');
    themeOptions.forEach(option => {
        option.addEventListener('change', function() {
            // Update tempo based on theme
            const theme = this.value;
            const defaultTempos = {
                'patriotic': 120,
                'romantic': 80,
                'relaxing': 70,
                'energetic': 140
            };
            tempoSlider.value = defaultTempos[theme] || 120;
            tempoValue.textContent = `${tempoSlider.value} BPM`;
        });
    });

    // Update tempo display
    tempoSlider.addEventListener('input', function() {
        tempoValue.textContent = `${this.value} BPM`;
    });

    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // Show loading state
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalButtonText = submitBtn.textContent;
        submitBtn.textContent = 'Generating...';
        submitBtn.disabled = true;
        
        // Hide previous error message if any
        errorMessage.textContent = '';
        errorMessage.style.display = 'none';
        
        try {
            // Get form data
            const formData = new FormData(form);
            formData.append('tempo', tempoSlider.value);
            formData.append('duration', durationSelect.value);

            // Send request to generate music
            const response = await fetch('/generate', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || 'Failed to generate music');
            }

            if (data.status === 'success') {
                // Update audio player
                audio.src = `/static/${data.file}`;
                downloadBtn.href = `/static/${data.file}`;
                downloadBtn.download = data.file;

                // Show player section
                playerSection.classList.remove('hidden');
                
                // Reset player state
                isPlaying = false;
                playIcon.classList.remove('hidden');
                pauseIcon.classList.add('hidden');
                
                // Scroll to player
                playerSection.scrollIntoView({ behavior: 'smooth' });
                
                // Show success message
                showMessage('Music generated successfully!', 'success');
            } else {
                throw new Error(data.message || 'Failed to generate music');
            }
        } catch (error) {
            console.error('Error:', error);
            showMessage(error.message, 'error');
        } finally {
            // Reset button state
            submitBtn.textContent = originalButtonText;
            submitBtn.disabled = false;
        }
    });

    function togglePlay() {
        if (isPlaying) {
            audio.pause();
            playIcon.classList.remove('hidden');
            pauseIcon.classList.add('hidden');
        } else {
            audio.play();
            playIcon.classList.add('hidden');
            pauseIcon.classList.remove('hidden');
        }
        isPlaying = !isPlaying;
    }

    function updateVolume() {
        audio.volume = volumeSlider.value / 100;
    }

    function seekTo() {
        const time = (seekBar.value * audio.duration) / 100;
        audio.currentTime = time;
    }

    function updateProgress() {
        const progress = (audio.currentTime / audio.duration) * 100;
        progressBar.style.width = `${progress}%`;
        seekBar.value = progress;
        currentTimeSpan.textContent = formatTime(audio.currentTime);
    }

    function updateDuration() {
        durationSpan.textContent = formatTime(audio.duration);
        seekBar.value = 0;
    }

    function formatTime(seconds) {
        const minutes = Math.floor(seconds / 60);
        seconds = Math.floor(seconds % 60);
        return `${minutes}:${seconds.toString().padStart(2, '0')}`;
    }

    function showMessage(message, type) {
        errorMessage.textContent = message;
        errorMessage.style.display = 'block';
        errorMessage.className = `message ${type}`;
        
        // Auto-hide success messages after 5 seconds
        if (type === 'success') {
            setTimeout(() => {
                errorMessage.style.display = 'none';
            }, 5000);
        }
    }
});
