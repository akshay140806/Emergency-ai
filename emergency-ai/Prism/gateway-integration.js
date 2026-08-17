/**
 * Integration Gateway Connection for Prism Admin Dashboard
 * Connects Prism to the unified integration gateway
 * No source code modification required - just include this script
 */

const GATEWAY_URL = 'http://localhost:5000';
let socket = null;
let isConnected = false;

// ============================================================================
// WEBSOCKET CONNECTION
// ============================================================================

function connectToGateway() {
    console.log('Connecting to Integration Gateway...');
    
    socket = io(`${GATEWAY_URL}/admin`);
    
    socket.on('connect', () => {
        console.log('✓ Connected to Integration Gateway');
        isConnected = true;
        updateConnectionStatus(true);
    });
    
    socket.on('disconnect', () => {
        console.log('✗ Disconnected from Integration Gateway');
        isConnected = false;
        updateConnectionStatus(false);
    });
    
    socket.on('incident_update', (data) => {
        console.log('Incident update received:', data);
        handleIncidentUpdate(data);
    });
    
    socket.on('responder_location_update', (data) => {
        console.log('Responder location update:', data);
        handleResponderLocationUpdate(data);
    });
}

function updateConnectionStatus(connected) {
    // Update UI to show connection status
    const statusBadges = document.querySelector('.status-badges');
    if (statusBadges) {
        const gatewayBadge = document.createElement('span');
        gatewayBadge.className = `status-badge ${connected ? 'online' : 'offline'}`;
        gatewayBadge.textContent = connected ? 'GATEWAY CONNECTED' : 'GATEWAY OFFLINE';
        gatewayBadge.id = 'gateway-status-badge';
        
        // Remove old badge if exists
        const oldBadge = document.getElementById('gateway-status-badge');
        if (oldBadge) oldBadge.remove();
        
        statusBadges.appendChild(gatewayBadge);
    }
}

// ============================================================================
// API FUNCTIONS
// ============================================================================

async function fetchIncidents(filters = {}) {
    try {
        const params = new URLSearchParams(filters);
        const response = await fetch(`${GATEWAY_URL}/api/admin/incidents?${params}`);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error fetching incidents:', error);
        return { incidents: [], count: 0 };
    }
}

async function updateIncidentStatus(incidentId, status, responders = []) {
    try {
        const response = await fetch(`${GATEWAY_URL}/api/admin/incident/${incidentId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                status: status,
                assigned_responders: responders
            })
        });
        return await response.json();
    } catch (error) {
        console.error('Error updating incident:', error);
        return { error: error.message };
    }
}

async function getAnalytics() {
    try {
        const response = await fetch(`${GATEWAY_URL}/api/admin/analytics`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching analytics:', error);
        return {};
    }
}

// ============================================================================
// DATA TRANSFORMATION
// ============================================================================

function transformIncidentForPrism(incident) {
    // Transform gateway format to prism format
    const severityMap = {
        'CRITICAL': 'critical',
        'HIGH': 'high',
        'MEDIUM': 'medium',
        'LOW': 'low'
    };
    
    // Determine severity from score
    let severity = 'medium';
    if (incident.severity_score > 80) severity = 'critical';
    else if (incident.severity_score > 60) severity = 'high';
    else if (incident.severity_score < 30) severity = 'low';
    
    return {
        id: incident.incident_id.substring(0, 8),
        type: incident.incident_type.toLowerCase(),
        location: incident.location,
        severity: severity,
        status: incident.status.toLowerCase(),
        timestamp: incident.timestamp,
        description: incident.description || '',
        affected: incident.affected_count,
        responders: incident.assigned_responders || [],
        confidence: incident.confidence,
        sources: ['Gateway']
    };
}

// ============================================================================
// UI UPDATE FUNCTIONS
// ============================================================================

function handleIncidentUpdate(data) {
    const incident = transformIncidentForPrism(data.incident);
    
    // Update incident list
    updateIncidentInList(incident);
    
    // Update metrics if statistics provided
    if (data.statistics) {
        updateDashboardMetrics(data.statistics);
    }
    
    // Show notification for new incidents
    if (data.type === 'NEW_INCIDENT') {
        showNotification('New Incident', `${incident.type} at ${incident.location}`, incident.severity);
    }
}

function updateIncidentInList(incident) {
    const incidentList = document.getElementById('incidentList');
    if (!incidentList) return;
    
    // Check if incident already exists
    const existingCard = document.querySelector(`[data-incident-id="${incident.id}"]`);
    
    const incidentCard = createIncidentCard(incident);
    
    if (existingCard) {
        existingCard.replaceWith(incidentCard);
    } else {
        incidentList.insertBefore(incidentCard, incidentList.firstChild);
    }
}

function createIncidentCard(incident) {
    const card = document.createElement('div');
    card.className = `incident-card ${incident.severity}`;
    card.setAttribute('data-incident-id', incident.id);
    
    const severityIcons = {
        'critical': '🔴',
        'high': '🟠',
        'medium': '🟡',
        'low': '🟢'
    };
    
    const typeIcons = {
        'fire': '🔥',
        'medical': '🏥',
        'police': '🚔',
        'distress': '⚠️'
    };
    
    card.innerHTML = `
        <div class="incident-header">
            <span class="incident-icon">${typeIcons[incident.type] || '📍'}</span>
            <span class="incident-type">${incident.type.toUpperCase()}</span>
            <span class="severity-badge ${incident.severity}">${severityIcons[incident.severity]} ${incident.severity.toUpperCase()}</span>
        </div>
        <div class="incident-location">${incident.location}</div>
        <div class="incident-meta">
            <span>👥 ${incident.affected} affected</span>
            <span>⏱️ ${formatTimestamp(incident.timestamp)}</span>
        </div>
        <div class="incident-status">Status: ${incident.status.toUpperCase()}</div>
    `;
    
    card.addEventListener('click', () => showIncidentDetails(incident));
    
    return card;
}

function updateDashboardMetrics(statistics) {
    // Update top metrics
    const activeIncidents = document.getElementById('activeIncidents');
    if (activeIncidents) {
        activeIncidents.textContent = statistics.total || 0;
    }
    
    const unitsActive = document.getElementById('unitsActive');
    if (unitsActive) {
        unitsActive.textContent = statistics.in_progress || 0;
    }
}

function showIncidentDetails(incident) {
    console.log('Show incident details:', incident);
    // Integrate with existing prism detail view
    // This would call existing prism functions if available
}

function handleResponderLocationUpdate(data) {
    console.log('Responder location update:', data);
    // Update responder markers on map
    // This would integrate with existing map functionality
}

function showNotification(title, message, severity) {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${severity}`;
    notification.innerHTML = `
        <div class="notification-title">${title}</div>
        <div class="notification-message">${message}</div>
    `;
    
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

// ============================================================================
// HELPER FUNCTIONS
// ============================================================================

function formatTimestamp(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = Math.floor((now - date) / 1000); // seconds
    
    if (diff < 60) return `${diff}s ago`;
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
    return date.toLocaleDateString();
}

// ============================================================================
// INITIALIZATION
// ============================================================================

async function initializeGatewayIntegration() {
    console.log('Initializing Integration Gateway connection...');
    
    try {
        // Connect WebSocket
        connectToGateway();
        
        // Load initial data
        const incidentsData = await fetchIncidents();
        console.log(`Loaded ${incidentsData.count} incidents from gateway`);
        
        // Display incidents
        if (incidentsData.incidents && incidentsData.incidents.length > 0) {
            incidentsData.incidents.forEach(inc => {
                const transformed = transformIncidentForPrism(inc);
                updateIncidentInList(transformed);
            });
        }
        
        // Load analytics
        const analytics = await getAnalytics();
        updateDashboardMetrics(analytics);
        
        // Set up periodic refresh (every 10 seconds)
        setInterval(async () => {
            if (isConnected) {
                const data = await fetchIncidents();
                // Update UI with latest data
            }
        }, 10000);
        
        console.log('✓ Gateway integration initialized successfully');
        
    } catch (error) {
        console.error('Failed to initialize gateway integration:', error);
    }
}

// ============================================================================
// AUTO-START
// ============================================================================

// Start when page loads
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeGatewayIntegration);
} else {
    initializeGatewayIntegration();
}

// Export functions for manual use
window.gatewayAPI = {
    fetchIncidents,
    updateIncidentStatus,
    getAnalytics,
    isConnected: () => isConnected
};

console.log('Gateway integration script loaded. Use window.gatewayAPI for manual control.');
