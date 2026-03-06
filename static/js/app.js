// API Base URL
const API_BASE = 'http://localhost:5000/api';

// Global variables
let currentHumanized = null;

// ============================================
// LOADING SPINNER
// ============================================

function showLoading(show = true) {
    const spinner = document.getElementById('loadingSpinner');
    if (show) {
        spinner.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    } else {
        spinner.style.display = 'none';
        document.body.style.overflow = 'auto';
    }
}

// ============================================
// FILE UPLOAD
// ============================================

function handleFileUpload(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) {
        return;
    }

    if (file.size > 2 * 1024 * 1024) {
        showNotification('File is too large. Please upload a file under 2MB.', 'warning');
        event.target.value = '';
        return;
    }

    const isPdf = file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf');
    if (isPdf) {
        if (!window.pdfjsLib) {
            showNotification('PDF support is not available. Please refresh and try again.', 'error');
            event.target.value = '';
            return;
        }

        showLoading(true);
        readPdfText(file)
            .then((text) => {
                document.getElementById('inputText').value = text.trim();
                showNotification('PDF loaded. Click Detect AI or Humanize.', 'success');
            })
            .catch(() => {
                showNotification('Could not read the PDF file.', 'error');
            })
            .finally(() => {
                showLoading(false);
            });
        return;
    }

    const reader = new FileReader();
    reader.onload = function(e) {
        const text = (e.target.result || '').toString();
        document.getElementById('inputText').value = text;
        showNotification('File loaded. Click Detect AI or Humanize.', 'success');
    };
    reader.onerror = function() {
        showNotification('Could not read the file.', 'error');
    };

    reader.readAsText(file);
}

function readPdfText(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = async function(e) {
            try {
                const typedArray = new Uint8Array(e.target.result);
                const pdf = await window.pdfjsLib.getDocument({ data: typedArray }).promise;
                let fullText = '';
                for (let pageNum = 1; pageNum <= pdf.numPages; pageNum += 1) {
                    const page = await pdf.getPage(pageNum);
                    const content = await page.getTextContent();
                    const pageText = content.items.map(item => item.str).join(' ');
                    fullText += pageText + '\n';
                }
                resolve(fullText);
            } catch (err) {
                reject(err);
            }
        };
        reader.onerror = function() {
            reject(new Error('PDF read failed'));
        };
        reader.readAsArrayBuffer(file);
    });
}


// ============================================
// HUMANIZE TEXT
// ============================================

async function humanizeText() {
    const text = document.getElementById('inputText').value.trim();
    const tone = document.querySelector('input[name="tone"]:checked').value;
    const useOpenAI = document.getElementById('useOpenAI').checked;
    
    if (!text) {
        showNotification('Please enter some text to humanize', 'warning');
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE}/humanize`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text: text,
                tone: tone,
                use_openai: useOpenAI
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Humanization failed');
        }
        
        currentHumanized = data;
        displayHumanizedOutput(data);
        showNotification('🚀 Humanization complete!', 'success');
        
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error humanizing text: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// ============================================
// DISPLAY HUMANIZED OUTPUT
// ============================================

function displayHumanizedOutput(data) {
    const outputText = document.getElementById('outputText');
    const resultsDiv = document.getElementById('humanizeResults');
    const improvementsList = document.getElementById('improvementsList');
    
    outputText.value = data.humanized_text;
    
    // Calculate improvements
    const improvements = [];
    
    if (data.original_readability && data.new_readability) {
        const readabilityImprovement = ((data.new_readability - data.original_readability) / Math.max(data.original_readability, 1) * 100);
        if (readabilityImprovement > 0) {
            improvements.push(`✓ Readability improved by <strong>${readabilityImprovement.toFixed(1)}%</strong>`);
        } else if (readabilityImprovement < 0) {
            improvements.push(`✓ Text maintained readability`);
        }
    }
    
    improvements.push(`✓ Tone set to: <strong>${data.tone.charAt(0).toUpperCase() + data.tone.slice(1)}</strong>`);
    
    improvementsList.innerHTML = improvements.map(imp => `<li class="improvement">${imp}</li>`).join('');
    
    resultsDiv.style.display = 'block';
}

// ============================================
// COPY TO CLIPBOARD
// ============================================

function copyToClipboard() {
    const outputText = document.getElementById('outputText');
    outputText.select();
    document.execCommand('copy');
    
    const button = event.target.closest('.btn');
    const originalHTML = button.innerHTML;
    button.innerHTML = '<span class="btn-icon">✓</span><span>Copied!</span>';
    
    setTimeout(() => {
        button.innerHTML = originalHTML;
    }, 2000);
    
    showNotification('✓ Copied to clipboard!', 'success');
}

// ============================================
// SAVE TO HISTORY
// ============================================

async function saveToHistory() {
    if (!currentHumanized) {
        showNotification('Please humanize text first', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/save-history`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                original_text: document.getElementById('inputText').value,
                humanized_text: document.getElementById('outputText').value,
                tone: document.querySelector('input[name="tone"]:checked').value
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showNotification('💾 Saved to history!', 'success');
            loadHistory();
        } else {
            throw new Error(data.error);
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error saving to history: ' + error.message, 'error');
    }
}

// ============================================
// LOAD HISTORY
// ============================================

async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/history`);
        const data = await response.json();
        
        const historyList = document.getElementById('historyList');
        
        if (!data.history || data.history.length === 0) {
            historyList.innerHTML = '<p class="text-muted text-center" style="padding: 20px; color: #999;">No history yet. Start transforming text!</p>';
            return;
        }
        
        historyList.innerHTML = data.history.map((item, index) => {
            const toneEmojis = {
                'professional': '💼',
                'friendly': '😊',
                'romantic': '💝'
            };
            const emoji = toneEmojis[item.tone] || '📝';
            
            return `
                <div class="history-item" onclick="loadFromHistory('${escapeQuotes(item.original_text)}', '${escapeQuotes(item.humanized_text)}', '${item.tone}')">
                    <div class="history-item-text" title="${item.original_text}">
                        "${item.original_text.substring(0, 45)}${item.original_text.length > 45 ? '...' : ''}"
                    </div>
                    <div class="history-item-tone">
                        <span>${emoji}</span> ${item.tone}
                    </div>
                </div>
            `;
        }).join('');
        
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// ============================================
// LOAD FROM HISTORY
// ============================================

function loadFromHistory(original, humanized, tone) {
    document.getElementById('inputText').value = original;
    document.getElementById('outputText').value = humanized;
    document.querySelector(`input[value="${tone}"]`).checked = true;
    document.getElementById('humanizeResults').style.display = 'block';
    
    // Scroll to output
    setTimeout(() => {
        document.getElementById('humanizeResults').scrollIntoView({ behavior: 'smooth' });
    }, 100);
    
    showNotification('📂 Loaded from history', 'success');
}

// ============================================
// CLEAR HISTORY
// ============================================

async function clearHistory() {
    if (!confirm('🗑️ Are you sure you want to clear all history? This cannot be undone.')) return;
    
    try {
        const response = await fetch(`${API_BASE}/clear-history`, {
            method: 'POST'
        });
        
        if (response.ok) {
            showNotification('✓ History cleared!', 'success');
            loadHistory();
        } else {
            throw new Error('Failed to clear history');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error clearing history: ' + error.message, 'error');
    }
}

// ============================================
// CLEAR TEXT
// ============================================

function clearText() {
    if (confirm('🗑️ Clear all text fields?')) {
        document.getElementById('inputText').value = '';
        document.getElementById('outputText').value = '';
        const fileInput = document.getElementById('fileInput');
        if (fileInput) {
            fileInput.value = '';
        }
        document.getElementById('humanizeResults').style.display = 'none';
        showNotification('✓ Cleared', 'success');
    }
}

// ============================================
// NOTIFICATIONS
// ============================================

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        padding: 15px 20px;
        border-radius: 10px;
        background: ${type === 'success' ? 'linear-gradient(135deg, #10b981 0%, #38ef7d 100%)' : 
                      type === 'error' ? 'linear-gradient(135deg, #f93b1d 0%, #ea1e63 100%)' :
                      type === 'warning' ? 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)' :
                      'linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%)'},
        color: white;
        font-weight: 600;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.2);
        z-index: 10000;
        animation: slideInRight 0.4s ease;
        max-width: 300px;
    `;
    
    notification.textContent = message;
    document.body.appendChild(notification);
    
    // Auto remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'fadeOut 0.4s ease';
        setTimeout(() => {
            notification.remove();
        }, 400);
    }, 3000);
}

// ============================================
// HELPER FUNCTIONS
// ============================================

function escapeQuotes(text) {
    return text.replace(/'/g, "\\'").replace(/"/g, '\\"');
}

// ============================================
// PAGE INITIALIZATION
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    loadHistory();

    if (window.pdfjsLib && window.pdfjsLib.GlobalWorkerOptions) {
        window.pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/4.0.379/pdf.worker.min.js';
    }

    const fileInput = document.getElementById('fileInput');
    if (fileInput) {
        fileInput.addEventListener('change', handleFileUpload);
    }
    
    // Add keyboard shortcuts
    document.addEventListener('keydown', function(event) {
        // Ctrl+Shift+H to humanize
        if (event.ctrlKey && event.shiftKey && event.code === 'KeyH') {
            event.preventDefault();
            humanizeText();
        }
    });
});
