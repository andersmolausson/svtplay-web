/**
 * SVTPlay-dl Web GUI - Frontend Application
 */

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('download-form');
    const progressSection = document.getElementById('progress-section');
    const progressFill = document.getElementById('progress-fill');
    const progressText = document.getElementById('progress-text');
    const browseBtn = document.getElementById('browse-btn');

    // Handle form submission
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const url = document.getElementById('url').value;
        const folder = document.getElementById('folder').value;
        const quality = document.getElementById('quality').value;

        // Show progress section
        progressSection.classList.remove('hidden');
        progressFill.style.width = '0%';
        progressText.textContent = 'Startar nedladdning...';

        try {
            // TODO: Implement actual download API call
            const response = await fetch('/api/download', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ url, folder, quality })
            });

            if (!response.ok) {
                throw new Error('Nedladdning misslyckades');
            }

            // TODO: Connect to WebSocket for progress updates
            // For now, simulate progress
            simulateProgress();

        } catch (error) {
            progressText.textContent = `Fel: ${error.message}`;
            console.error('Download error:', error);
        }
    });

    // Browse button (TODO: Implement folder picker modal)
    browseBtn.addEventListener('click', () => {
        alert('Mappväljare kommer snart!');
    });

    // Simulate progress (temporary, will be replaced with WebSocket)
    function simulateProgress() {
        let progress = 0;
        const interval = setInterval(() => {
            progress += Math.random() * 10;
            if (progress >= 100) {
                progress = 100;
                clearInterval(interval);
                progressText.textContent = 'Klar!';
            } else {
                progressText.textContent = `Laddar ner... ${Math.round(progress)}%`;
            }
            progressFill.style.width = `${progress}%`;
        }, 500);
    }
});
