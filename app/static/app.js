/**
 * SVTPlay-dl Web GUI - Frontend Application
 */

document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const form = document.getElementById('download-form');
    const urlInput = document.getElementById('url');
    const folderInput = document.getElementById('folder');
    const qualitySelect = document.getElementById('quality');
    const downloadBtn = document.getElementById('download-btn');
    const progressSection = document.getElementById('progress-section');
    const progressFill = document.getElementById('progress-fill');
    const progressText = document.getElementById('progress-text');

    // Modal elements
    const browseBtn = document.getElementById('browse-btn');
    const modal = document.getElementById('folder-modal');
    const modalClose = document.getElementById('modal-close');
    const breadcrumb = document.getElementById('breadcrumb');
    const folderList = document.getElementById('folder-list');
    const newFolderInput = document.getElementById('new-folder-name');
    const createFolderBtn = document.getElementById('create-folder-btn');
    const selectFolderBtn = document.getElementById('select-folder-btn');

    // State
    let currentPath = '';
    let ws = null;

    // Folder picker
    browseBtn.addEventListener('click', () => {
        modal.classList.remove('hidden');
        loadFolders('');
    });

    modalClose.addEventListener('click', closeModal);

    modal.addEventListener('click', (e) => {
        if (e.target === modal) closeModal();
    });

    function closeModal() {
        modal.classList.add('hidden');
    }

    async function loadFolders(path) {
        currentPath = path;
        updateBreadcrumb(path);

        try {
            const url = path ? `/api/folders/${path}` : '/api/folders';
            const response = await fetch(url);
            const data = await response.json();

            renderFolders(data.folders);
        } catch (error) {
            console.error('Error loading folders:', error);
            folderList.innerHTML = '<li class="empty">Kunde inte ladda mappar</li>';
        }
    }

    function updateBreadcrumb(path) {
        const parts = path ? path.split('/').filter(Boolean) : [];
        let html = '<span class="breadcrumb-item" data-path="">Rot</span>';

        let currentPath = '';
        for (const part of parts) {
            currentPath += (currentPath ? '/' : '') + part;
            html += `<span class="breadcrumb-item" data-path="${currentPath}">${part}</span>`;
        }

        breadcrumb.innerHTML = html;

        // Add click handlers
        breadcrumb.querySelectorAll('.breadcrumb-item').forEach(item => {
            item.addEventListener('click', () => {
                loadFolders(item.dataset.path);
            });
        });
    }

    function renderFolders(folders) {
        if (folders.length === 0) {
            folderList.innerHTML = '<li class="empty">Inga undermappar</li>';
            return;
        }

        folderList.innerHTML = folders.map(folder =>
            `<li data-path="${folder.path}">${folder.name}</li>`
        ).join('');

        // Add click handlers
        folderList.querySelectorAll('li:not(.empty)').forEach(item => {
            item.addEventListener('click', () => {
                loadFolders(item.dataset.path);
            });
        });
    }

    createFolderBtn.addEventListener('click', async () => {
        const name = newFolderInput.value.trim();
        if (!name) return;

        try {
            const response = await fetch('/api/folders', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ path: currentPath, name })
            });

            if (response.ok) {
                newFolderInput.value = '';
                loadFolders(currentPath);
            }
        } catch (error) {
            console.error('Error creating folder:', error);
        }
    });

    selectFolderBtn.addEventListener('click', () => {
        folderInput.value = currentPath || '/';
        closeModal();
    });

    // Download handling
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const url = urlInput.value.trim();
        const folder = folderInput.value;
        const quality = qualitySelect.value;

        if (!url) return;

        // Disable form
        downloadBtn.disabled = true;
        downloadBtn.textContent = 'Laddar ner...';

        // Show progress
        progressSection.classList.remove('hidden');
        progressFill.style.width = '0%';
        progressText.textContent = 'Ansluter...';
        progressText.className = 'status-pending';

        // Connect WebSocket
        connectWebSocket(url, folder, quality);
    });

    function connectWebSocket(url, folder, quality) {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        ws = new WebSocket(`${protocol}//${window.location.host}/api/ws/download`);

        ws.onopen = () => {
            // Send download request
            ws.send(JSON.stringify({ url, folder, quality }));
        };

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);

            // Update progress
            progressFill.style.width = `${data.progress}%`;
            progressText.textContent = data.message;
            progressText.className = `status-${data.status}`;

            // Handle completion
            if (data.status === 'completed' || data.status === 'failed') {
                ws.close();
                downloadBtn.disabled = false;
                downloadBtn.textContent = 'Ladda ner';

                if (data.status === 'completed') {
                    urlInput.value = '';
                }
            }
        };

        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            progressText.textContent = 'Anslutningsfel';
            progressText.className = 'status-failed';
            downloadBtn.disabled = false;
            downloadBtn.textContent = 'Ladda ner';
        };

        ws.onclose = () => {
            console.log('WebSocket closed');
        };
    }
});
