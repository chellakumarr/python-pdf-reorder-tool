document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const fileDetailsContainer = document.getElementById('file-details-container');
    const selectedFileName = document.getElementById('selected-file-name');
    const selectedFileSize = document.getElementById('selected-file-size');
    const removeFileBtn = document.getElementById('remove-file-btn');
    const statusContainer = document.getElementById('status-container');
    const statusMessage = document.getElementById('status-message');
    const submitBtn = document.getElementById('submit-btn');
    const btnSpinner = document.getElementById('btn-spinner');
    const uploadForm = document.getElementById('upload-form');
    const resultContainer = document.getElementById('result-container');
    const renameInput = document.getElementById('rename-input');
    const proceedBtn = document.getElementById('proceed-btn');
    const resetBtn = document.getElementById('reset-btn');

    let selectedFile = null;
    let processedBlobUrl = null;

    // Trigger click on file input when clicking drop zone
    dropZone.addEventListener('click', (e) => {
        if (e.target !== fileInput) {
            fileInput.click();
        }
    });

    // Drag and drop event listeners
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.add('drag-over');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.remove('drag-over');
        }, false);
    });

    dropZone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            handleFileSelection(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelection(e.target.files[0]);
        }
    });

    // Remove file action
    removeFileBtn.addEventListener('click', (e) => {
        e.stopPropagation(); // Avoid triggering drop zone click
        resetFileSelection();
    });

    // Reset flow action
    resetBtn.addEventListener('click', () => {
        resetFileSelection();
        resultContainer.classList.add('hidden');
        uploadForm.classList.remove('hidden');
        // Revoke the object URL to free up memory
        if (processedBlobUrl) {
            URL.revokeObjectURL(processedBlobUrl);
            processedBlobUrl = null;
        }
        if (renameInput) {
            renameInput.value = '';
        }
    });

    function handleFileSelection(file) {
        if (!file.name.toLowerCase().endsWith('.pdf')) {
            showStatus('Please select a valid PDF file.', 'error');
            resetFileSelection();
            return;
        }

        selectedFile = file;
        
        // Update details UI
        selectedFileName.textContent = file.name;
        selectedFileSize.textContent = formatBytes(file.size);
        
        // Toggle view states
        fileDetailsContainer.classList.remove('hidden');
        dropZone.classList.add('hidden');
        submitBtn.classList.remove('disabled');
        submitBtn.removeAttribute('disabled');
        
        // Hide stale errors
        hideStatus();
    }

    function resetFileSelection() {
        selectedFile = null;
        fileInput.value = '';
        fileDetailsContainer.classList.add('hidden');
        dropZone.classList.remove('hidden');
        submitBtn.classList.add('disabled');
        submitBtn.setAttribute('disabled', 'true');
        hideStatus();
    }

    function showStatus(message, type = 'info') {
        statusMessage.textContent = message;
        statusMessage.className = `status-message ${type}`;
        statusContainer.classList.remove('hidden');
    }

    function hideStatus() {
        statusContainer.classList.add('hidden');
    }

    // Format bytes to human readable format
    function formatBytes(bytes, decimals = 2) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    }

    // Submit form handler
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        if (!selectedFile) return;

        // Set loading states
        submitBtn.setAttribute('disabled', 'true');
        btnSpinner.classList.remove('hidden');
        submitBtn.querySelector('span').textContent = 'Processing...';
        showStatus('Uploading and reordering pages...', 'info');

        const formData = new FormData();
        formData.append('pdf_file', selectedFile);

        try {
            const response = await fetch('/reorder', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                // Parse error message
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
            }

            // Get response as binary PDF blob
            const blob = await response.blob();
            processedBlobUrl = URL.createObjectURL(blob);
            
            // Pre-populate rename input with the base name + suffix
            if (renameInput && selectedFile) {
                const originalName = selectedFile.name;
                const baseName = originalName.substring(0, originalName.lastIndexOf('.')) || originalName;
                renameInput.value = `${baseName}_reordered`;
            }
            
            // Switch screen to success result
            uploadForm.classList.add('hidden');
            resultContainer.classList.remove('hidden');
            hideStatus();

        } catch (error) {
            console.error('Error during upload:', error);
            showStatus(error.message || 'An error occurred during reordering.', 'error');
        } finally {
            // Restore button states
            submitBtn.removeAttribute('disabled');
            btnSpinner.classList.add('hidden');
            submitBtn.querySelector('span').textContent = 'Reorder PDF';
        }
    });

    // Handle proceed and auto-download
    proceedBtn.addEventListener('click', () => {
        if (!processedBlobUrl || !selectedFile) return;

        const originalName = selectedFile.name;
        const baseName = originalName.substring(0, originalName.lastIndexOf('.')) || originalName;
        const inputVal = renameInput.value.trim();
        const filename = inputVal || `${baseName}_reordered`;
        const finalFilename = filename.toLowerCase().endsWith('.pdf') ? filename : `${filename}.pdf`;

        const tempLink = document.createElement('a');
        tempLink.href = processedBlobUrl;
        tempLink.download = finalFilename;
        document.body.appendChild(tempLink);
        tempLink.click();
        document.body.removeChild(tempLink);
    });
});
