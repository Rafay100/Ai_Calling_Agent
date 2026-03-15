/**
 * AI Calling Agent - Frontend JavaScript
 * Handles API calls and UI interactions
 */

// API Base URL
const API_BASE = '';

/**
 * Fetch data from API with error handling
 */
async function fetchAPI(endpoint) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error(`Error fetching ${endpoint}:`, error);
        throw error;
    }
}

/**
 * Load dashboard analytics
 */
async function loadDashboard() {
    try {
        // Load analytics
        const analytics = await fetchAPI('/api/analytics');
        updateStats(analytics);
        updateSentiment(analytics);
        
        // Load recent calls
        await loadCalls();
    } catch (error) {
        console.error('Error loading dashboard:', error);
        showError('Failed to load dashboard data');
    }
}

/**
 * Update statistics display
 */
function updateStats(data) {
    document.getElementById('totalCalls').textContent = data.overview.total_calls || 0;
    document.getElementById('completedCalls').textContent = data.overview.completed_calls || 0;
    document.getElementById('avgDuration').textContent = 
        data.duration.average_minutes ? `${data.duration.average_minutes.toFixed(1)} min` : '0 min';
    document.getElementById('avgSentiment').textContent = 
        `${(data.sentiment.average_score * 100).toFixed(0)}%`;
    document.getElementById('completionRate').textContent = 
        `${data.overview.completion_rate.toFixed(1)}%`;
    document.getElementById('messagesPerCall').textContent = 
        data.messages_per_call || 0;
}

/**
 * Update sentiment distribution
 */
function updateSentiment(data) {
    const distribution = data.sentiment.distribution || {};
    document.getElementById('positiveCount').textContent = distribution.positive || 0;
    document.getElementById('neutralCount').textContent = distribution.neutral || 0;
    document.getElementById('negativeCount').textContent = distribution.negative || 0;
}

/**
 * Load and display calls
 */
async function loadCalls() {
    try {
        const data = await fetchAPI('/api/call?limit=10');
        displayCalls(data.calls || []);
    } catch (error) {
        console.error('Error loading calls:', error);
        document.getElementById('callsTableBody').innerHTML = `
            <tr>
                <td colspan="7" class="text-center">
                    <p class="text-muted">Failed to load calls. Please refresh.</p>
                </td>
            </tr>
        `;
    }
}

/**
 * Display calls in table
 */
function displayCalls(calls) {
    const tbody = document.getElementById('callsTableBody');
    
    if (!calls || calls.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="text-center">
                    <p class="text-muted">No calls yet. Make a test call!</p>
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = calls.map(call => `
        <tr>
            <td><strong>#${call.id}</strong></td>
            <td>${formatPhoneNumber(call.from_number)}</td>
            <td>${getStatusBadge(call.status)}</td>
            <td>${formatDuration(call.duration_seconds)}</td>
            <td>${getSentimentBadge(call.sentiment, call.sentiment_score)}</td>
            <td style="max-width: 300px; overflow: hidden; text-overflow: ellipsis;">
                ${call.summary ? call.summary.substring(0, 80) + '...' : 'No summary'}
            </td>
            <td>
                <button class="btn btn-primary btn-sm" onclick="viewCallDetails(${call.id})">
                    View
                </button>
            </td>
        </tr>
    `).join('');
}

/**
 * Get status badge HTML
 */
function getStatusBadge(status) {
    const badges = {
        'completed': 'badge-success',
        'in_progress': 'badge-info',
        'initiated': 'badge-warning',
        'failed': 'badge-danger',
        'busy': 'badge-danger',
        'no_answer': 'badge-warning'
    };
    
    const badgeClass = badges[status?.toLowerCase()] || 'badge-warning';
    return `<span class="badge ${badgeClass}">${status || 'Unknown'}</span>`;
}

/**
 * Get sentiment badge HTML
 */
function getSentimentBadge(sentiment, score) {
    if (!sentiment) return '<span class="text-muted">-</span>';
    
    const icons = {
        'positive': '😊',
        'neutral': '😐',
        'negative': '😞'
    };
    
    const colors = {
        'positive': 'sentiment-positive',
        'neutral': 'sentiment-neutral',
        'negative': 'sentiment-negative'
    };
    
    const icon = icons[sentiment.toLowerCase()] || '😐';
    const color = colors[sentiment.toLowerCase()] || 'sentiment-neutral';
    const scoreText = score ? ` (${(score * 100).toFixed(0)}%)` : '';
    
    return `<span class="sentiment ${color}">${icon}${scoreText}</span>`;
}

/**
 * Format phone number
 */
function formatPhoneNumber(number) {
    if (!number) return 'Unknown';
    // Simple formatting - can be enhanced
    return number;
}

/**
 * Format duration
 */
function formatDuration(seconds) {
    if (!seconds) return '-';
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return mins > 0 ? `${mins}m ${secs}s` : `${secs}s`;
}

/**
 * View call details in modal
 */
async function viewCallDetails(callId) {
    const modal = document.getElementById('callModal');
    const content = document.getElementById('callModalContent');
    
    modal.style.display = 'flex';
    content.innerHTML = `
        <div class="text-center">
            <div class="spinner"></div>
            <p class="text-muted">Loading...</p>
        </div>
    `;
    
    try {
        const data = await fetchAPI(`/api/analytics/calls/${callId}`);
        displayCallDetails(data);
    } catch (error) {
        content.innerHTML = `
            <p class="text-muted text-center">Failed to load call details</p>
        `;
    }
}

/**
 * Display call details in modal
 */
function displayCallDetails(data) {
    const call = data.call;
    const transcript = data.transcript || [];
    const logs = data.logs || [];
    
    const content = document.getElementById('callModalContent');
    content.innerHTML = `
        <div class="grid-2" style="margin-bottom: 2rem;">
            <div>
                <p><strong>Call ID:</strong> #${call.id}</p>
                <p><strong>Twilio SID:</strong> ${call.call_sid}</p>
                <p><strong>From:</strong> ${formatPhoneNumber(call.from_number)}</p>
                <p><strong>To:</strong> ${formatPhoneNumber(call.to_number)}</p>
            </div>
            <div>
                <p><strong>Status:</strong> ${getStatusBadge(call.status)}</p>
                <p><strong>Duration:</strong> ${formatDuration(call.duration_seconds)}</p>
                <p><strong>Sentiment:</strong> ${getSentimentBadge(call.sentiment, call.sentiment_score)}</p>
                <p><strong>Language:</strong> ${call.language || 'N/A'}</p>
            </div>
        </div>
        
        ${call.summary ? `
            <div class="card" style="background: var(--light);">
                <h3 style="margin-bottom: 1rem;">📝 Summary</h3>
                <p>${call.summary}</p>
            </div>
        ` : ''}
        
        ${transcript.length > 0 ? `
            <div style="margin-top: 2rem;">
                <h3 style="margin-bottom: 1rem;">💬 Transcript</h3>
                <div style="max-height: 400px; overflow-y: auto; background: var(--light); padding: 1rem; border-radius: 8px;">
                    ${transcript.map(msg => `
                        <div style="margin-bottom: 1rem; padding: 0.75rem; background: white; border-radius: 8px;">
                            <strong style="color: ${msg.role === 'user' ? 'var(--primary)' : 'var(--secondary)'};">
                                ${msg.role === 'user' ? '👤 Caller' : '🤖 Assistant'}:
                            </strong>
                            <p style="margin-top: 0.5rem;">${escapeHtml(msg.content)}</p>
                            <small class="text-muted">${formatTimestamp(msg.timestamp)}</small>
                        </div>
                    `).join('')}
                </div>
            </div>
        ` : ''}
        
        ${logs.length > 0 ? `
            <div style="margin-top: 2rem;">
                <h3 style="margin-bottom: 1rem;">📋 System Logs</h3>
                <div style="max-height: 200px; overflow-y: auto; background: var(--dark); color: #10B981; padding: 1rem; border-radius: 8px; font-family: monospace;">
                    ${logs.map(log => `
                        <div style="margin-bottom: 0.5rem;">
                            <span style="color: ${getLogLevelColor(log.level)}">[${log.level}]</span>
                            <span>${log.event_type}</span>
                            <span class="text-muted">${formatTimestamp(log.timestamp)}</span>
                        </div>
                    `).join('')}
                </div>
            </div>
        ` : ''}
    `;
}

/**
 * Close modal
 */
function closeModal() {
    document.getElementById('callModal').style.display = 'none';
}

/**
 * Get log level color
 */
function getLogLevelColor(level) {
    const colors = {
        'INFO': '#10B981',
        'WARNING': '#F59E0B',
        'ERROR': '#EF4444',
        'DEBUG': '#6B7280'
    };
    return colors[level?.toUpperCase()] || '#6B7280';
}

/**
 * Format timestamp
 */
function formatTimestamp(timestamp) {
    if (!timestamp) return '';
    return new Date(timestamp).toLocaleString();
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Show error message
 */
function showError(message) {
    console.error(message);
    // Could implement toast notification here
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('callModal');
    if (event.target === modal) {
        closeModal();
    }
}
