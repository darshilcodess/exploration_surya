document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('file-input');
    const uploadBtn = document.getElementById('upload-btn');
    const refreshBtn = document.getElementById('refresh-btn');
    const docList = document.getElementById('doc-list');
    const viewerSection = document.getElementById('viewer-section');
    const loadingOverlay = document.getElementById('loading-overlay');
    const closeViewer = document.getElementById('close-viewer');

    const elements = {
        title: document.getElementById('viewer-title'),
        original: document.getElementById('original-preview'),
        raw: document.querySelector('#raw-text pre'),
        reconstructed: document.getElementById('reconstructed-html')
    };

    // Load documents on startup
    fetchDocuments();

    // Upload Logic
    uploadBtn.addEventListener('click', async () => {
        console.log('Upload button clicked');
        const file = fileInput.files[0];
        console.log('Selected file:', file);
        if (!file) {
            alert('Please select a file first.');
            return;
        }

        const formData = new FormData();
        formData.append('file', file);

        showLoading(true);
        try {
            console.log('Sending request to /api/upload');
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            console.log('Response status:', response.status);
            if (!response.ok) {
                const errorData = await response.json();
                console.error('Upload failed details:', errorData);
                throw new Error('Upload failed');
            }
            
            const doc = await response.json();
            console.log('Document uploaded successfuly:', doc);
            
            // Periodically check for processing completion
            pollProcessing(doc.id);
        } catch (error) {
            console.error(error);
            alert('Error uploading document.');
            showLoading(false);
        }
    });

    async function fetchDocuments() {
        try {
            const response = await fetch('/api/documents');
            const documents = await response.json();
            renderDocList(documents);
        } catch (error) {
            console.error('Error fetching documents:', error);
        }
    }

    function renderDocList(docs) {
        if (docs.length === 0) {
            docList.innerHTML = '<div class="empty-state">No documents uploaded yet</div>';
            return;
        }

        docList.innerHTML = docs.map(doc => `
            <li class="doc-item">
                <div class="doc-info">
                    <h4>${doc.filename}</h4>
                    <span>${new Date(doc.created_at).toLocaleDateString()}</span>
                </div>
                <button class="btn ghost view-btn" data-id="${doc.id}">View</button>
            </li>
        `).join('');

        // Add event listeners to view buttons
        document.querySelectorAll('.view-btn').forEach(btn => {
            btn.addEventListener('click', () => loadDocumentDetail(btn.dataset.id));
        });
    }

    async function loadDocumentDetail(id) {
        showLoading(true);
        try {
            const response = await fetch(`/api/documents/${id}`);
            const doc = await response.json();
            
            if (!doc.raw_text) {
                alert('Document is still being processed. Please wait a moment.');
                showLoading(false);
                return;
            }

            displayDocument(doc);
        } catch (error) {
            console.error('Error loading document detail:', error);
            alert('Could not load document details.');
        } finally {
            showLoading(false);
        }
    }

    function displayDocument(doc) {
        elements.title.textContent = doc.filename;
        
        // Panel 1: Original (PDF or Image)
        const ext = doc.filepath.split('.').pop().toLowerCase();
        const fileUrl = doc.filepath.replace('backend/uploads', '/uploads');
        
        if (ext === 'pdf') {
            elements.original.innerHTML = `<iframe src="${fileUrl}" width="100%" height="100%" style="border:none;"></iframe>`;
        } else {
            elements.original.innerHTML = `<img src="${fileUrl}" alt="Original Document" style="width:100%; height:auto;">`;
        }

        // Panel 2: Raw Text
        elements.raw.textContent = doc.raw_text || "No text extracted.";

        // Panel 3: Reconstruction
        elements.reconstructed.innerHTML = doc.reconstructed_html || "<p>No reconstruction available.</p>";

        viewerSection.classList.remove('hidden');
        viewerSection.scrollIntoView({ behavior: 'smooth' });
    }

    async function pollProcessing(id) {
        const interval = setInterval(async () => {
            try {
                const response = await fetch(`/api/documents/${id}`);
                const doc = await response.json();
                
                if (doc.raw_text) {
                    clearInterval(interval);
                    showLoading(false);
                    fetchDocuments();
                    loadDocumentDetail(id);
                }
            } catch (error) {
                console.error('Polling error:', error);
            }
        }, 3000);
    }

    function showLoading(show) {
        if (show) loadingOverlay.classList.remove('hidden');
        else loadingOverlay.classList.add('hidden');
    }

    closeViewer.addEventListener('click', () => {
        viewerSection.classList.add('hidden');
    });

    refreshBtn.addEventListener('click', fetchDocuments);
});
