// Document Chatbot Frontend JavaScript

const API_BASE = '';  // Same origin

// DOM Elements
const uploadForm = document.getElementById('uploadForm');
const fileInput = document.getElementById('fileInput');
const fileName = document.getElementById('fileName');
const uploadStatus = document.getElementById('uploadStatus');
const chatForm = document.getElementById('chatForm');
const queryInput = document.getElementById('queryInput');
const chatMessages = document.getElementById('chatMessages');
const clearBtn = document.getElementById('clearBtn');
const statusBar = document.getElementById('statusBar');
const statusText = document.getElementById('statusText');
const toast = document.getElementById('toast');

// State
let isUploaded = false;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkStatus();
    setupEventListeners();
    addSystemMessage('👋 Hey there! Welcome to your Document Chatbot! Upload any PDF, Word doc, Excel file, or text file to get started.');
    
    // Add helpful tips after a short delay
    setTimeout(() => {
        addSystemMessage('💡 Try asking: "summarize", "what\'s in this document", "suggest improvements", or any specific question!');
    }, 1500);
});

function setupEventListeners() {
    // File input change
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            fileName.textContent = e.target.files[0].name;
        } else {
            fileName.textContent = 'No file chosen';
        }
    });

    // Upload form submit
    uploadForm.addEventListener('submit', handleUpload);

    // Chat form submit
    chatForm.addEventListener('submit', handleQuery);

    // Clear button
    clearBtn.addEventListener('click', handleClear);
}

async function checkStatus() {
    try {
        const response = await fetch(`${API_BASE}/api/health`);
        const data = await response.json();
        
        if (data.status === 'healthy') {
            updateStatus('Ready', 'success');
        }
    } catch (error) {
        updateStatus('Connection error', 'error');
        console.error('Status check failed:', error);
    }
}

async function handleUpload(e) {
    e.preventDefault();
    
    const file = fileInput.files[0];
    if (!file) {
        showToast('Please select a file', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    try {
        updateStatus('Uploading...', 'loading');
        showUploadStatus('Uploading and processing document...', 'loading');

        const response = await fetch(`${API_BASE}/api/upload`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            isUploaded = true;
            showUploadStatus(
                `✅ ${data.message}<br>
                📄 File: ${data.filename}<br>
                📊 Length: ${data.text_length.toLocaleString()} characters`,
                'success'
            );
            updateStatus('Document loaded', 'success');
            showToast('Document uploaded successfully!', 'success');
            addSystemMessage(`📄 Awesome! "${data.filename}" is now loaded. Fire away with your questions!`);
            
            // Show example questions
            setTimeout(() => {
                addSystemMessage(`🎯 Quick ideas: Try "summarize", "what's in this document", "suggest improvements", or ask anything specific!`);
            }, 1000);
            
            // Reset form
            uploadForm.reset();
            fileName.textContent = 'No file chosen';
        } else {
            showUploadStatus(`❌ ${data.error}`, 'error');
            updateStatus('Upload failed', 'error');
            showToast('Upload failed: ' + data.error, 'error');
        }
    } catch (error) {
        showUploadStatus(`❌ Upload failed: ${error.message}`, 'error');
        updateStatus('Upload error', 'error');
        showToast('Upload error: ' + error.message, 'error');
        console.error('Upload error:', error);
    }
}

async function handleQuery(e) {
    e.preventDefault();

    const query = queryInput.value.trim();
    if (!query) return;

    if (!isUploaded) {
        showToast('Please upload a document first', 'error');
        return;
    }

    // Add user message
    addMessage(query, 'user');
    queryInput.value = '';

    // Show loading
    const loadingId = addMessage('Thinking...', 'bot', true);

    try {
        const response = await fetch(`${API_BASE}/api/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query })
        });

        const data = await response.json();

        // Remove loading message
        removeMessage(loadingId);

        if (response.ok) {
            addMessage(data.response, 'bot');
        } else {
            addMessage(`❌ Error: ${data.error}`, 'bot');
            showToast('Query failed', 'error');
        }
    } catch (error) {
        removeMessage(loadingId);
        addMessage(`❌ Error: ${error.message}`, 'bot');
        showToast('Query error', 'error');
        console.error('Query error:', error);
    }
}

async function handleClear() {
    if (!confirm('Are you sure you want to clear all documents and chat history?')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/api/clear`, {
            method: 'POST'
        });

        if (response.ok) {
            isUploaded = false;
            chatMessages.innerHTML = '';
            addSystemMessage('✨ All cleared! Upload a new document whenever you\'re ready. I\'m here to help! 😊');
            updateStatus('Ready', 'success');
            showToast('Cleared successfully', 'success');
            showUploadStatus('', '');
            uploadStatus.style.display = 'none';
        } else {
            showToast('Clear failed', 'error');
        }
    } catch (error) {
        showToast('Clear error', 'error');
        console.error('Clear error:', error);
    }
}

function addMessage(text, type, isLoading = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    const messageId = Date.now();
    messageDiv.id = `msg-${messageId}`;
    
    if (isLoading) {
        messageDiv.innerHTML = '<span class="loading"></span> Thinking...';
    } else {
        messageDiv.textContent = text;
    }
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageId;
}

function addSystemMessage(text) {
    addMessage(text, 'system');
}

function removeMessage(messageId) {
    const message = document.getElementById(`msg-${messageId}`);
    if (message) {
        message.remove();
    }
}

function updateStatus(text, status) {
    statusText.textContent = text;
    const icon = statusBar.querySelector('i');
    
    icon.className = 'fas ';
    if (status === 'success') {
        icon.className += 'fa-circle-check';
        icon.style.color = 'var(--secondary-color)';
    } else if (status === 'error') {
        icon.className += 'fa-circle-xmark';
        icon.style.color = 'var(--danger-color)';
    } else if (status === 'loading') {
        icon.className += 'fa-spinner fa-spin';
        icon.style.color = 'var(--primary-color)';
    }
}

function showUploadStatus(message, type) {
    uploadStatus.innerHTML = message;
    uploadStatus.className = `upload-status ${type}`;
    uploadStatus.style.display = message ? 'block' : 'none';
}

function showToast(message, type = 'success') {
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}
