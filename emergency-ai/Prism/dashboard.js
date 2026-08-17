// State
const state = {
    incidents: [],
    selectedIncident: null,
    simulationMode: false,
    map: null,
    activeSimulation: null,
    simulationTimers: [],
    callbackTimer: null,
    callbackSeconds: 0,
    greenCorridorTimer: null
};

// Sample Data
const sampleIncidents = [
    {
        id: 'INC-001',
        type: 'Traffic Accident',
        severity: 'critical',
        location: 'Anna Nagar, Chennai',
        lat: 13.0850,
        lng: 80.2101,
        time: '14:23',
        status: 'active',
        sources: ['text', 'voice'],
        input: {
            original: 'anna nagar la accident, two car collision',
            interpreted: 'Accident reported in Anna Nagar involving two vehicles'
        },
        details: {
            'Vehicles Involved': '2',
            'Casualties': '3 injured',
            'Traffic Impact': 'Severe',
            'Response Unit': 'AMB-101'
        }
    },
    {
        id: 'INC-002',
        type: 'Medical Emergency',
        severity: 'high',
        location: 'T. Nagar, Chennai',
        lat: 13.0418,
        lng: 80.2341,
        time: '14:15',
        status: 'active',
        sources: ['text'],
        input: {
            original: 'T nagar la patient ku chest pain',
            interpreted: 'Patient with chest pain in T. Nagar'
        },
        details: {
            'Patient Condition': 'Critical',
            'Age': '65 years',
            'Response Unit': 'AMB-205'
        }
    },
    {
        id: 'INC-003',
        type: 'Fire Incident',
        severity: 'critical',
        location: 'Adyar, Chennai',
        lat: 13.0067,
        lng: 80.2548,
        time: '14:10',
        status: 'active',
        sources: ['voice', 'image'],
        input: {
            original: 'Adyar la fire, building ku pukai varuthu',
            interpreted: 'Fire reported in Adyar, smoke coming from building'
        },
        details: {
            'Building Type': 'Commercial',
            'Floor Affected': '3rd Floor',
            'Evacuation': 'In Progress',
            'Fire Units': '3'
        }
    },
    {
        id: 'INC-004',
        type: 'Road Blockage',
        severity: 'medium',
        location: 'Nungambakkam, Chennai',
        lat: 13.0569,
        lng: 80.2425,
        time: '14:05',
        status: 'active',
        sources: ['text'],
        input: {
            original: 'Nungambakkam road block achu',
            interpreted: 'Road blockage reported in Nungambakkam'
        },
        details: {
            'Blockage Type': 'Vehicle Breakdown',
            'Lanes Affected': '1 of 3',
            'Traffic Flow': 'Moderate'
        }
    }
];

function mapGatewayStatusToDashboardStatus(rawStatus) {
    const status = (rawStatus || '').toUpperCase();
    if (status === 'PENDING' || status === 'IN_PROGRESS') return 'active';
    if (status === 'RESOLVED') return 'resolved';
    return (rawStatus || 'active').toLowerCase();
}

function inferIncidentSources(incident) {
    const sources = [];
    if (incident.reporter_id === 'mobile_app_user') {
        sources.push('mobile');
    }
    if (incident.reporter_phone && incident.reporter_phone !== 'Not provided') {
        sources.push('voice');
    }
    if (sources.length === 0) {
        sources.push('text');
    }
    return sources;
}

function toDashboardIncident(inc) {
    return {
        id: inc.incident_id,
        type: inc.incident_type || 'Unknown',
        severity: getSeverityLevel(inc.severity_score),
        location: inc.location || 'Unknown',
        lat: 13.0827,
        lng: 80.2707,
        time: formatTime(inc.timestamp),
        timestampRaw: inc.timestamp || '',
        status: mapGatewayStatusToDashboardStatus(inc.status),
        sources: inferIncidentSources(inc),
        input: {
            original: inc.description || 'Emergency report',
            interpreted: inc.description || 'Emergency report'
        },
        details: {
            'Incident ID': (inc.incident_id || '').substring(0, 8),
            'Reporter': inc.reporter_name || 'Anonymous',
            'Contact': inc.reporter_phone || 'Not provided',
            'Confidence': Math.round((inc.confidence || 0) * 100) + '%',
            'Affected': inc.affected_count || '1',
            'Status': inc.status || 'PENDING'
        },
        reporter_phone: inc.reporter_phone,
        reporter_name: inc.reporter_name
    };
}

function sortIncidentsNewestFirst(incidents) {
    return [...incidents].sort((a, b) => {
        const ta = new Date(a.timestampRaw || 0).getTime();
        const tb = new Date(b.timestampRaw || 0).getTime();
        return tb - ta;
    });
}

// Initialize
function init() {
    bootSequence();
}

// Boot Sequence
function bootSequence() {
    const messages = [
        'CONNECTING SYSTEM...',
        'LOADING INCIDENT DATA...',
        'AI MULTILINGUAL MODULE ACTIVE'
    ];
    
    const container = document.getElementById('bootMessages');
    let delay = 0;
    
    messages.forEach((msg, idx) => {
        setTimeout(() => {
            const el = document.createElement('div');
            el.className = 'boot-message';
            el.textContent = msg;
            container.appendChild(el);
            
            if (idx === messages.length - 1) {
                setTimeout(() => openDashboard(), 800);
            }
        }, delay);
        delay += 700;
    });
}

// Open Dashboard
function openDashboard() {
    const entry = document.getElementById('entryScreen');
    const dashboard = document.getElementById('mainDashboard');
    
    entry.classList.add('opening');
    dashboard.classList.add('active');
    
    setTimeout(() => {
        entry.style.display = 'none';
        initDashboard();
    }, 1000);
}

// Initialize Dashboard
function initDashboard() {
    // Fetch real incidents from gateway
    fetchIncidentsFromGateway();
    startLiveMetrics();
    setupWebSocketListener();
    
    // Event listeners
    document.getElementById('modeToggle').addEventListener('click', toggleMode);
    document.getElementById('insightsBtn').addEventListener('click', openInsights);
    document.getElementById('closeInsights').addEventListener('click', closeInsights);
    document.getElementById('closeMap').addEventListener('click', closeMap);
    document.getElementById('simulateCallBtn').addEventListener('click', () => startCallSimulation('single'));
    document.getElementById('simulateFusionBtn').addEventListener('click', () => startCallSimulation('fusion'));
    document.getElementById('simulateMassBtn').addEventListener('click', () => startCallSimulation('mass'));
    document.getElementById('stopSimBtn').addEventListener('click', stopSimulation);
    document.getElementById('resetSimBtn').addEventListener('click', resetSimulation);
    document.getElementById('callbackBtn').addEventListener('click', startCallback);
    document.getElementById('endCallbackBtn').addEventListener('click', endCallback);
    document.getElementById('voiceBtn').addEventListener('click', openVoiceCommand);
    document.getElementById('closeVoice').addEventListener('click', closeVoiceCommand);
    
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            renderIncidents(e.target.dataset.filter);
        });
    });
}

// Fetch incidents from gateway API
async function fetchIncidentsFromGateway() {
    try {
        const selectedId = state.selectedIncident?.id;
        const previousTopId = state.incidents[0]?.id;
        const response = await fetch('http://localhost:5000/api/admin/incidents');
        if (!response.ok) throw new Error('Failed to fetch incidents');
        
        const data = await response.json();
        if (data.incidents && data.incidents.length > 0) {
            state.incidents = sortIncidentsNewestFirst(data.incidents.map(toDashboardIncident));

            if (selectedId) {
                state.selectedIncident = state.incidents.find(i => i.id === selectedId) || null;
            }

            const latestId = state.incidents[0]?.id;
            const hasNewTopIncident = latestId && previousTopId && latestId !== previousTopId;
            if (hasNewTopIncident) {
                state.selectedIncident = state.incidents[0];
                renderLiveResponse(state.selectedIncident);
            }

            if (!state.selectedIncident && state.incidents.length > 0) {
                state.selectedIncident = state.incidents[0];
                renderLiveResponse(state.selectedIncident);
            }

            renderIncidents();
            renderIntelligence();
        } else {
            // Fallback to sample data
            state.incidents = [...sampleIncidents];
            renderIncidents();
        }
    } catch (error) {
        console.warn('Could not fetch from gateway, using sample data:', error);
        state.incidents = [...sampleIncidents];
        renderIncidents();
    }
}

// Setup WebSocket listener for real-time updates
function setupWebSocketListener() {
    let pollingStarted = false;
    const startPollingFallback = () => {
        if (pollingStarted) return;
        pollingStarted = true;
        setInterval(fetchIncidentsFromGateway, 5000);
    };

    try {
        const socket = io('http://localhost:5000/admin', {
            path: '/socket.io/',
            transports: ['websocket', 'polling'],
            upgrade: false
        });
        
        socket.on('connect', () => {
            console.log('Connected to incident stream');
        });
        
        socket.on('incident_update', (data) => {
            console.log('Incident update received:', data);
            const incident = data.incident;
            
            // Update incident in list
            const existingIdx = state.incidents.findIndex(i => i.id === incident.incident_id);
            const newIncident = toDashboardIncident(incident);
            
            if (existingIdx >= 0) {
                state.incidents[existingIdx] = newIncident;
            } else {
                state.incidents.unshift(newIncident);
            }

            state.incidents = sortIncidentsNewestFirst(state.incidents);
            
            renderIncidents();

            // Auto-focus latest live incident for real-time command workflow.
            state.selectedIncident = newIncident;
            renderIntelligence();
            renderLiveResponse(newIncident);

            if (state.selectedIncident?.id === incident.incident_id) {
                state.selectedIncident = newIncident;
                renderIntelligence();
            }
        });
        
        socket.on('disconnect', () => {
            console.log('Disconnected from incident stream');
            startPollingFallback();
        });

        socket.on('connect_error', (error) => {
            console.warn('WebSocket connect error, using polling:', error);
            startPollingFallback();
        });
    } catch (error) {
        console.warn('WebSocket not available, using polling:', error);
        startPollingFallback();
    }
}

function getSeverityLevel(scoreOrNumber) {
    const score = typeof scoreOrNumber === 'number' ? scoreOrNumber : 50;
    if (score >= 80) return 'critical';
    if (score >= 60) return 'high';
    if (score >= 40) return 'medium';
    return 'low';
}

function formatTime(isoString) {
    if (!isoString) return '--:--';
    const date = new Date(isoString);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

// Live Metrics Animation
function startLiveMetrics() {
    setInterval(() => {
        // Animate lives saved
        const livesSaved = document.getElementById('livesSaved');
        if (livesSaved) {
            const current = parseInt(livesSaved.textContent);
            if (Math.random() > 0.7) {
                livesSaved.textContent = current + 1;
                livesSaved.style.transform = 'scale(1.2)';
                setTimeout(() => {
                    livesSaved.style.transform = 'scale(1)';
                }, 300);
            }
        }
        
        // Animate response time
        const avgResponse = document.getElementById('avgResponse');
        if (avgResponse) {
            const times = ['4.2m', '4.1m', '4.3m', '4.0m'];
            avgResponse.textContent = times[Math.floor(Math.random() * times.length)];
        }
    }, 5000);
}

// Voice Command
function openVoiceCommand() {
    const modal = document.getElementById('voiceModal');
    modal.classList.add('active');
    
    // Simulate voice recognition
    const voiceText = document.getElementById('voiceText');
    const commands = [
        'Listening...',
        'Processing...',
        'Command recognized!',
        'Opening analytics...'
    ];
    
    let index = 0;
    const interval = setInterval(() => {
        voiceText.textContent = commands[index];
        index++;
        if (index >= commands.length) {
            clearInterval(interval);
            setTimeout(() => {
                closeVoiceCommand();
                openInsights();
            }, 1000);
        }
    }, 1500);
}

function closeVoiceCommand() {
    document.getElementById('voiceModal').classList.remove('active');
}

// Render Incidents
function renderIncidents(filter = 'all') {
    const list = document.getElementById('incidentList');
    let filtered = state.incidents;
    
    if (filter === 'critical') {
        filtered = state.incidents.filter(i => i.severity === 'critical');
    } else if (filter === 'active') {
        filtered = state.incidents.filter(i => i.status === 'active');
    }

    document.getElementById('activeIncidents').textContent = state.incidents.filter(i => i.status === 'active').length;
    
    list.innerHTML = filtered.map(incident => `
        <div class="incident-card ${state.selectedIncident?.id === incident.id ? 'selected' : ''}" 
             onclick="selectIncident('${incident.id}')">
            <div class="incident-header">
                <span class="incident-id">${incident.id.substring(0, 8)}</span>
                <span class="severity-badge ${incident.severity}">${incident.severity}</span>
            </div>
            <div class="incident-type">${incident.type}</div>
            <div class="incident-location">📍 ${incident.location}</div>
            <div class="incident-input">
                <div class="input-original">"${incident.input.original}"</div>
                <div class="input-interpreted">→ ${incident.input.interpreted}</div>
            </div>
            <div class="incident-meta">
                <span>${incident.time}</span>
                <div class="source-icons">
                    ${incident.sources.includes('text') ? '<span class="source-icon">📝</span>' : ''}
                    ${incident.sources.includes('voice') ? '<span class="source-icon">🎤</span>' : ''}
                    ${incident.sources.includes('image') ? '<span class="source-icon">📷</span>' : ''}
                    ${incident.sources.includes('mobile') ? '<span class="source-icon">📱</span>' : ''}
                </div>
            </div>
        </div>
    `).join('');
}

// Select Incident
async function selectIncident(id) {
    state.selectedIncident = state.incidents.find(i => i.id === id);
    if (!state.selectedIncident) return;

    renderIncidents();
    renderIntelligence();
    renderLiveResponse(state.selectedIncident);
    
    // Open map when incident is clicked
    openMap();

    // Pull latest incident details from gateway for left-click detail drilldown.
    try {
        const response = await fetch(`http://localhost:5000/api/admin/incident/${id}`);
        if (!response.ok) return;
        const payload = await response.json();
        const detailsIncident = payload.incident;
        if (!detailsIncident) return;

        const idx = state.incidents.findIndex(i => i.id === id);
        if (idx >= 0) {
            const merged = {
                ...state.incidents[idx],
                details: {
                    ...state.incidents[idx].details,
                    'Reporter': detailsIncident.reporter_name || 'Anonymous',
                    'Contact': detailsIncident.reporter_phone || 'Not provided',
                    'Status': detailsIncident.status || 'PENDING',
                    'Affected': detailsIncident.affected_count || 1,
                    'Confidence': Math.round((detailsIncident.confidence || 0) * 100) + '%',
                    'Assigned Responders': (detailsIncident.assigned_responders || []).length || 0
                }
            };
            state.incidents[idx] = merged;
            state.selectedIncident = merged;
            renderIncidents();
            renderIntelligence();
            renderLiveResponse(merged);
        }
    } catch (error) {
        console.warn('Could not fetch incident details:', error);
    }
}

function renderLiveResponse(incident) {
    if (!incident) return;

    const statusIndicator = document.querySelector('.status-indicator');
    const statusText = document.querySelector('.status-text');
    if (statusIndicator && statusText) {
        statusIndicator.classList.remove('idle', 'incoming');
        statusIndicator.classList.add('active');
        statusText.textContent = `LIVE RESPONSE: ${incident.type} at ${incident.location}`;
    }

    document.getElementById('callInterface').style.display = 'block';
    document.getElementById('massEmergencyPanel').style.display = 'none';
    document.getElementById('fusionPanel').style.display = 'none';
    document.getElementById('callerName').textContent = incident.reporter_name || 'Emergency Caller';
    document.getElementById('callerNumber').textContent = incident.reporter_phone || 'Not provided';
    document.getElementById('callTimer').textContent = 'LIVE';
    document.getElementById('transcriptHeader').textContent = 'Live Incident Log';

    const transcript = document.getElementById('transcriptMessages');
    transcript.innerHTML = `
        <div class="transcript-message caller">
            <div class="message-label">Incoming Report</div>
            <div class="message-text">${incident.input?.original || 'Emergency reported'}</div>
        </div>
        <div class="transcript-message system">
            <div class="message-label">Command Center</div>
            <div class="message-text">Unit dispatch initiated. Green corridor monitoring enabled.</div>
        </div>
    `;

    const aiPanel = document.getElementById('aiResponsePanel');
    const aiAnalysis = document.getElementById('aiAnalysis');
    const dispatch = document.getElementById('dispatchAction');
    aiPanel.style.display = 'block';

    aiAnalysis.innerHTML = `
        <div class="analysis-item">
            <span class="analysis-label">Location Detected</span>
            <span class="analysis-value">${incident.location}</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Incident Type</span>
            <span class="analysis-value">${incident.type}</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Severity</span>
            <span class="analysis-value" style="color: #DC2626;">${incident.severity.toUpperCase()}</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Priority</span>
            <span class="analysis-value">${incident.severity === 'critical' ? 'P1 - Immediate' : 'P2 - Urgent'}</span>
        </div>
    `;

    dispatch.innerHTML = `
        <div class="dispatch-icon">🚑</div>
        <div class="dispatch-details">
            <div class="dispatch-title">Responder Deployment Active</div>
            <div class="dispatch-info">Tracking ${incident.id.substring(0, 8)} • <span style="text-decoration: underline; cursor: pointer;" onclick="openMap()">View on Map</span></div>
        </div>
    `;

    activateGreenCorridor();
}

// Render Intelligence
function renderIntelligence() {
    const content = document.getElementById('intelContent');
    const incident = state.selectedIncident;
    
    if (!incident) {
        content.innerHTML = `
            <div class="no-selection">
                <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
                    <circle cx="24" cy="24" r="20" stroke="#CBD5E1" stroke-width="2"/>
                    <path d="M24 16v16M16 24h16" stroke="#CBD5E1" stroke-width="2"/>
                </svg>
                <p>Select an incident to view details</p>
            </div>
        `;
        return;
    }
    
    content.innerHTML = `
        <div class="intel-section">
            <h3>Incident Details</h3>
            <div class="intel-data">
                ${Object.entries(incident.details).map(([key, value]) => `
                    <div class="data-row">
                        <span class="data-label">${key}</span>
                        <span class="data-value">${value}</span>
                    </div>
                `).join('')}
            </div>
        </div>
        
        <div class="intel-section">
            <h3>AI Analysis</h3>
            <div class="intel-data">
                <div class="data-row">
                    <span class="data-label">Confidence</span>
                    <span class="data-value">94%</span>
                </div>
                <div class="data-row">
                    <span class="data-label">Priority</span>
                    <span class="data-value">P1 - Immediate</span>
                </div>
                <div class="data-row">
                    <span class="data-label">ETA</span>
                    <span class="data-value">4:12 min</span>
                </div>
            </div>
        </div>
    `;
}

// Render Overview
function renderOverview() {
    const chart = document.getElementById('activityChart');
    const data = [45, 62, 38, 71, 55, 48, 67];
    const max = Math.max(...data);
    
    chart.innerHTML = data.map(value => {
        const height = (value / max) * 100;
        return `<div class="chart-bar" style="height: ${height}%"></div>`;
    }).join('');
}

// Open Map
function openMap() {
    const modal = document.getElementById('mapModal');
    const incident = state.selectedIncident;
    
    modal.classList.add('active');
    document.getElementById('mapTitle').textContent = incident.location;
    document.getElementById('mapStatus').innerHTML = 
        `<span class="severity-badge ${incident.severity}">${incident.severity}</span>`;
    
    // Initialize Leaflet map with better Chennai view
    if (!state.map) {
        state.map = L.map('map').setView([incident.lat, incident.lng], 15);
        
        // Use better tile layer for clearer roads
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: 19
        }).addTo(state.map);
    } else {
        state.map.setView([incident.lat, incident.lng], 15);
    }
    
    // Clear existing markers
    state.map.eachLayer(layer => {
        if (layer instanceof L.Marker) {
            state.map.removeLayer(layer);
        }
    });
    
    // Add incident marker
    const redIcon = L.divIcon({
        className: 'custom-marker',
        html: '<div style="background: #DC2626; width: 24px; height: 24px; border-radius: 50%; border: 3px solid white; box-shadow: 0 2px 8px rgba(0,0,0,0.3);"></div>',
        iconSize: [24, 24]
    });
    
    L.marker([incident.lat, incident.lng], { icon: redIcon })
        .addTo(state.map)
        .bindPopup(`<b>${incident.type}</b><br>${incident.location}`)
        .openPopup();
    
    // Add ambulance marker (simulated position)
    const ambulanceLat = incident.lat - 0.02;
    const ambulanceLng = incident.lng - 0.02;
    
    const greenIcon = L.divIcon({
        className: 'custom-marker',
        html: '<div style="background: #10B981; width: 20px; height: 20px; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 8px rgba(0,0,0,0.3);"></div>',
        iconSize: [20, 20]
    });
    
    const ambulanceMarker = L.marker([ambulanceLat, ambulanceLng], { icon: greenIcon })
        .addTo(state.map)
        .bindPopup('Ambulance AMB-101');
    
    // Draw route
    const route = L.polyline([
        [ambulanceLat, ambulanceLng],
        [incident.lat, incident.lng]
    ], {
        color: '#10B981',
        weight: 4,
        opacity: 0.7,
        dashArray: '10, 10'
    }).addTo(state.map);
    
    // Animate ambulance
    animateAmbulance(ambulanceMarker, [ambulanceLat, ambulanceLng], [incident.lat, incident.lng]);
    
    // Update unit info
    document.getElementById('unitInfo').innerHTML = `
        <div class="data-row">
            <span class="data-label">Unit ID</span>
            <span class="data-value">AMB-101</span>
        </div>
        <div class="data-row">
            <span class="data-label">Status</span>
            <span class="data-value">EN ROUTE</span>
        </div>
        <div class="data-row">
            <span class="data-label">Distance</span>
            <span class="data-value">2.3 km</span>
        </div>
        <div class="data-row">
            <span class="data-label">ETA</span>
            <span class="data-value">4:12</span>
        </div>
    `;
}

// Animate Ambulance
function animateAmbulance(marker, start, end) {
    let progress = 0;
    const duration = 10000; // 10 seconds
    const startTime = Date.now();
    
    function update() {
        const elapsed = Date.now() - startTime;
        progress = Math.min(elapsed / duration, 1);
        
        const lat = start[0] + (end[0] - start[0]) * progress;
        const lng = start[1] + (end[1] - start[1]) * progress;
        
        marker.setLatLng([lat, lng]);
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    update();
}

// Close Map
function closeMap() {
    document.getElementById('mapModal').classList.remove('active');
}

// Toggle Mode
function toggleMode() {
    state.simulationMode = !state.simulationMode;
    const btn = document.getElementById('modeToggle');
    const text = document.getElementById('modeText');
    
    if (state.simulationMode) {
        text.textContent = 'SIMULATION MODE';
        startSimulation();
    } else {
        text.textContent = 'LIVE MODE';
        stopSimulation();
    }
}

let simulationInterval;

function startSimulation() {
    simulationInterval = setInterval(() => {
        // Add new incident
        const newIncident = {
            id: `INC-${String(Math.floor(Math.random() * 1000)).padStart(3, '0')}`,
            type: ['Traffic Accident', 'Medical Emergency', 'Fire Incident'][Math.floor(Math.random() * 3)],
            severity: ['critical', 'high', 'medium'][Math.floor(Math.random() * 3)],
            location: 'Simulated Location',
            lat: 13.0 + Math.random() * 0.1,
            lng: 80.2 + Math.random() * 0.1,
            time: new Date().toTimeString().slice(0, 5),
            status: 'active',
            sources: ['text'],
            input: {
                original: 'Simulated incident',
                interpreted: 'Automated simulation data'
            },
            details: {
                'Status': 'Simulated',
                'Priority': 'P' + Math.ceil(Math.random() * 3)
            }
        };
        
        state.incidents.unshift(newIncident);
        if (state.incidents.length > 10) state.incidents.pop();
        renderIncidents();
        
        // Update metrics
        document.getElementById('activeIncidents').textContent = state.incidents.length;
    }, 5000);
}

function stopSimulation() {
    if (simulationInterval) {
        clearInterval(simulationInterval);
    }
}

// Open Insights
function openInsights() {
    const modal = document.getElementById('insightsModal');
    modal.classList.add('active');
    
    // Draw trend chart
    drawTrendChart();
}

function drawTrendChart() {
    const canvas = document.getElementById('trendCanvas');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;
    
    // Clear canvas
    ctx.clearRect(0, 0, width, height);
    
    // Data points
    const data = [45, 52, 38, 65, 48, 42, 55, 40, 35, 30, 28, 25];
    const labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const max = Math.max(...data);
    const padding = 40;
    const chartWidth = width - padding * 2;
    const chartHeight = height - padding * 2;
    
    // Draw grid
    ctx.strokeStyle = '#E2E8F0';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 5; i++) {
        const y = padding + (chartHeight / 5) * i;
        ctx.beginPath();
        ctx.moveTo(padding, y);
        ctx.lineTo(width - padding, y);
        ctx.stroke();
    }
    
    // Draw line
    ctx.strokeStyle = '#1E40AF';
    ctx.lineWidth = 3;
    ctx.beginPath();
    
    data.forEach((value, index) => {
        const x = padding + (chartWidth / (data.length - 1)) * index;
        const y = padding + chartHeight - (value / max) * chartHeight;
        
        if (index === 0) {
            ctx.moveTo(x, y);
        } else {
            ctx.lineTo(x, y);
        }
    });
    
    ctx.stroke();
    
    // Draw points
    ctx.fillStyle = '#1E40AF';
    data.forEach((value, index) => {
        const x = padding + (chartWidth / (data.length - 1)) * index;
        const y = padding + chartHeight - (value / max) * chartHeight;
        
        ctx.beginPath();
        ctx.arc(x, y, 4, 0, Math.PI * 2);
        ctx.fill();
    });
    
    // Draw labels
    ctx.fillStyle = '#64748B';
    ctx.font = '10px Inter';
    ctx.textAlign = 'center';
    labels.forEach((label, index) => {
        const x = padding + (chartWidth / (data.length - 1)) * index;
        ctx.fillText(label, x, height - 10);
    });
    
    // Draw title
    ctx.fillStyle = '#0F172A';
    ctx.font = 'bold 12px Inter';
    ctx.textAlign = 'left';
    ctx.fillText('Incident Reduction Over Time', padding, 20);
}

// Close Insights
function closeInsights() {
    document.getElementById('insightsModal').classList.remove('active');
}

// Call Simulation
let callTimer;
let callSeconds = 0;
let trafficSignals = [];

function startCallSimulation(mode) {
    state.activeSimulation = mode;
    
    // Hide start buttons, show control buttons
    document.getElementById('simulateCallBtn').style.display = 'none';
    document.getElementById('simulateFusionBtn').style.display = 'none';
    document.getElementById('simulateMassBtn').style.display = 'none';
    document.getElementById('stopSimBtn').style.display = 'flex';
    document.getElementById('resetSimBtn').style.display = 'flex';
    
    const statusIndicator = document.querySelector('.status-indicator');
    const statusText = document.querySelector('.status-text');
    
    statusIndicator.classList.remove('idle');
    statusIndicator.classList.add('incoming');
    
    if (mode === 'mass') {
        statusText.textContent = 'MASS EMERGENCY DETECTED';
        simulateMassEmergency();
    } else {
        const callInterface = document.getElementById('callInterface');
        callInterface.style.display = 'block';
        statusText.textContent = mode === 'single' ? 'Incoming emergency call...' : 'Receiving multiple emergency inputs...';
        
        // Start call timer
        callSeconds = 0;
        callTimer = setInterval(() => {
            callSeconds++;
            const mins = Math.floor(callSeconds / 60).toString().padStart(2, '0');
            const secs = (callSeconds % 60).toString().padStart(2, '0');
            document.getElementById('callTimer').textContent = `${mins}:${secs}`;
        }, 1000);
        
        // Clear previous messages
        document.getElementById('transcriptMessages').innerHTML = '';
        document.getElementById('aiResponsePanel').style.display = 'none';
        document.getElementById('fusionPanel').style.display = 'none';
        document.getElementById('greenCorridorStatus').style.display = 'none';
        
        if (mode === 'single') {
            simulateSingleCall();
        } else {
            simulateFusionCall();
        }
    }
}

function stopSimulation() {
    // Clear all timers
    if (callTimer) clearInterval(callTimer);
    state.simulationTimers.forEach(timer => clearTimeout(timer));
    state.simulationTimers = [];
    
    const statusIndicator = document.querySelector('.status-indicator');
    const statusText = document.querySelector('.status-text');
    
    statusIndicator.classList.remove('incoming', 'active');
    statusIndicator.classList.add('idle');
    statusText.textContent = 'Simulation stopped';
    
    // Keep interface visible but stop animations
}

function resetSimulation() {
    // Stop everything
    stopSimulation();
    
    // Reset UI
    document.getElementById('callInterface').style.display = 'none';
    document.getElementById('greenCorridorStatus').style.display = 'none';
    document.getElementById('massEmergencyPanel').style.display = 'none';
    document.getElementById('callbackInterface').style.display = 'none';
    document.getElementById('transcriptMessages').innerHTML = '';
    document.getElementById('aiResponsePanel').style.display = 'none';
    document.getElementById('fusionPanel').style.display = 'none';
    document.getElementById('updatesList').innerHTML = '';
    document.getElementById('callbackMessages').innerHTML = '';
    
    // Close map if open
    closeMap();
    
    // Show start buttons again
    document.getElementById('simulateCallBtn').style.display = 'flex';
    document.getElementById('simulateFusionBtn').style.display = 'flex';
    document.getElementById('simulateMassBtn').style.display = 'flex';
    document.getElementById('stopSimBtn').style.display = 'none';
    document.getElementById('resetSimBtn').style.display = 'none';
    
    const statusIndicator = document.querySelector('.status-indicator');
    const statusText = document.querySelector('.status-text');
    statusIndicator.classList.remove('incoming', 'active');
    statusIndicator.classList.add('idle');
    statusText.textContent = 'Ready to receive emergency inputs';
    
    state.activeSimulation = null;
}

function simulateSingleCall() {
    const messages = document.getElementById('transcriptMessages');
    document.getElementById('transcriptHeader').textContent = 'Live Transcript';
    
    // Caller message 1
    const t1 = setTimeout(() => {
        addTranscriptMessage('caller', 
            'Anna nagar la accident achu! Two car collision, rendu peru injured!',
            'Accident in Anna Nagar! Two car collision, two people injured!'
        );
    }, 1000);
    state.simulationTimers.push(t1);
    
    // System acknowledgment
    const t2 = setTimeout(() => {
        addTranscriptMessage('system',
            'Emergency received. Processing location and details...'
        );
    }, 2500);
    state.simulationTimers.push(t2);
    
    // Caller message 2
    const t3 = setTimeout(() => {
        addTranscriptMessage('caller',
            'Please ambulance fast ah anupunga! Romba serious!',
            'Please send ambulance quickly! Very serious!'
        );
    }, 4000);
    state.simulationTimers.push(t3);
    
    // AI Analysis
    const t4 = setTimeout(() => {
        showAIResponse();
    }, 5500);
    state.simulationTimers.push(t4);
    
    // Dispatch ambulance
    const t5 = setTimeout(() => {
        dispatchAmbulance();
    }, 7000);
    state.simulationTimers.push(t5);
    
    // Activate green corridor
    const t6 = setTimeout(() => {
        activateGreenCorridor();
    }, 8500);
    state.simulationTimers.push(t6);
}

function simulateFusionCall() {
    document.getElementById('transcriptHeader').textContent = 'Multiple Input Sources Detected';
    document.getElementById('fusionPanel').style.display = 'block';
    
    const fusionSources = document.getElementById('fusionSources');
    fusionSources.innerHTML = '';
    
    // Source 1: Text message
    const t1 = setTimeout(() => {
        addFusionSource('text', '📱', 'SMS Report', 
            'anna nagar accident... two car... people hurt',
            '14:23:15', '67%');
    }, 1000);
    state.simulationTimers.push(t1);
    
    // Source 2: Voice call
    const t2 = setTimeout(() => {
        addFusionSource('voice', '🎤', 'Voice Call', 
            'Anna nagar junction la... [unclear]... ambulance venum... serious accident',
            '14:23:22', '71%');
    }, 2500);
    state.simulationTimers.push(t2);
    
    // Source 3: Social media
    const t3 = setTimeout(() => {
        addFusionSource('social', '🌐', 'Social Media', 
            'Major accident at Anna Nagar! Traffic blocked. Need help! #ChennaiTraffic',
            '14:23:28', '82%');
    }, 4000);
    state.simulationTimers.push(t3);
    
    // Source 4: Image analysis
    const t4 = setTimeout(() => {
        addFusionSource('image', '📷', 'Image Analysis', 
            'AI detected: 2 vehicles, visible damage, people on ground, Anna Nagar area',
            '14:23:35', '89%');
    }, 5500);
    state.simulationTimers.push(t4);
    
    // Fusion analysis
    const t5 = setTimeout(() => {
        showFusionResult();
    }, 7500);
    state.simulationTimers.push(t5);
    
    // Dispatch
    const t6 = setTimeout(() => {
        dispatchAmbulance();
    }, 9500);
    state.simulationTimers.push(t6);
    
    // Green corridor
    const t7 = setTimeout(() => {
        activateGreenCorridor();
    }, 11000);
    state.simulationTimers.push(t7);
}

function addFusionSource(type, icon, label, content, time, confidence) {
    const fusionSources = document.getElementById('fusionSources');
    const sourceDiv = document.createElement('div');
    sourceDiv.className = `fusion-source ${type}`;
    
    sourceDiv.innerHTML = `
        <div class="source-header">
            <span class="source-icon-badge">${icon}</span>
            <span>${label}</span>
        </div>
        <div class="source-content">${content}</div>
        <div class="source-meta">
            <span>Received: ${time}</span>
            <span class="confidence-badge">Confidence: ${confidence}</span>
        </div>
    `;
    
    fusionSources.appendChild(sourceDiv);
}

function showFusionResult() {
    const fusionResult = document.getElementById('fusionResult');
    const fusionResultContent = document.getElementById('fusionResultContent');
    
    fusionResult.style.display = 'block';
    
    fusionResultContent.innerHTML = `
        <div class="analysis-item">
            <span class="analysis-label">Sources Fused</span>
            <span class="analysis-value">4 inputs merged</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Location Accuracy</span>
            <span class="analysis-value">Anna Nagar Junction (96% confidence)</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Incident Type</span>
            <span class="analysis-value">Traffic Accident - Multi-vehicle</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Severity Assessment</span>
            <span class="analysis-value" style="color: #DC2626;">CRITICAL</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Casualties Predicted</span>
            <span class="analysis-value">2-3 injured (High confidence)</span>
        </div>
        
        <div class="fusion-comparison">
            <div class="comparison-column">
                <div class="comparison-title">Before Fusion</div>
                <div class="comparison-item">
                    <span class="comparison-label">Confidence</span>
                    <span class="comparison-value">67-89%</span>
                </div>
                <div class="comparison-item">
                    <span class="comparison-label">Location</span>
                    <span class="comparison-value">Unclear</span>
                </div>
                <div class="comparison-item">
                    <span class="comparison-label">Details</span>
                    <span class="comparison-value">Fragmented</span>
                </div>
            </div>
            <div class="comparison-column">
                <div class="comparison-title">After Fusion</div>
                <div class="comparison-item">
                    <span class="comparison-label">Confidence</span>
                    <span class="comparison-value" style="color: #10B981;">96%</span>
                </div>
                <div class="comparison-item">
                    <span class="comparison-label">Location</span>
                    <span class="comparison-value" style="color: #10B981;">Precise</span>
                </div>
                <div class="comparison-item">
                    <span class="comparison-label">Details</span>
                    <span class="comparison-value" style="color: #10B981;">Complete</span>
                </div>
            </div>
        </div>
    `;
}

function addTranscriptMessage(type, text, translation = null) {
    const messages = document.getElementById('transcriptMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `transcript-message ${type}`;
    
    messageDiv.innerHTML = `
        <div class="message-label">${type === 'caller' ? 'Caller' : 'AI System'}</div>
        <div class="message-text">${text}</div>
        ${translation ? `<div class="message-translation">→ ${translation}</div>` : ''}
    `;
    
    messages.appendChild(messageDiv);
    messages.scrollTop = messages.scrollHeight;
}

function showAIResponse() {
    const panel = document.getElementById('aiResponsePanel');
    const analysis = document.getElementById('aiAnalysis');
    
    panel.style.display = 'block';
    
    analysis.innerHTML = `
        <div class="analysis-item">
            <span class="analysis-label">Location Detected</span>
            <span class="analysis-value">Anna Nagar, Chennai</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Incident Type</span>
            <span class="analysis-value">Traffic Accident</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Severity</span>
            <span class="analysis-value" style="color: #DC2626;">CRITICAL</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Casualties</span>
            <span class="analysis-value">2 Injured</span>
        </div>
        <div class="analysis-item">
            <span class="analysis-label">Confidence</span>
            <span class="analysis-value">96%</span>
        </div>
    `;
}

function dispatchAmbulance() {
    const dispatch = document.getElementById('dispatchAction');
    
    dispatch.innerHTML = `
        <div class="dispatch-icon">🚑</div>
        <div class="dispatch-details">
            <div class="dispatch-title">Ambulance AMB-101 Dispatched</div>
            <div class="dispatch-info">Unit en route to Anna Nagar • ETA: 6 minutes • <span style="text-decoration: underline; cursor: pointer;" onclick="selectIncident('INC-LIVE')">View on Map</span></div>
        </div>
    `;
    
    // Create new incident
    const newIncident = {
        id: 'INC-LIVE',
        type: 'Traffic Accident',
        severity: 'critical',
        location: 'Anna Nagar, Chennai',
        lat: 13.0850,
        lng: 80.2101,
        time: new Date().toTimeString().slice(0, 5),
        status: 'active',
        sources: ['voice'],
        input: {
            original: 'Anna nagar la accident achu! Two car collision',
            interpreted: 'Accident in Anna Nagar involving two vehicles'
        },
        details: {
            'Vehicles Involved': '2',
            'Casualties': '2 injured',
            'Traffic Impact': 'Severe',
            'Response Unit': 'AMB-101',
            'Status': 'DISPATCHED'
        }
    };
    
    state.incidents.unshift(newIncident);
    renderIncidents();
    
    // Don't auto-open map - let user click to view
}

function activateGreenCorridor() {
    const corridor = document.getElementById('greenCorridorStatus');
    corridor.style.display = 'block';

    if (state.greenCorridorTimer) {
        clearInterval(state.greenCorridorTimer);
        state.greenCorridorTimer = null;
    }

    document.getElementById('signalsControlled').textContent = '0/8';
    
    // Simulate signal control progress
    let signalCount = 0;
    state.greenCorridorTimer = setInterval(() => {
        signalCount++;
        document.getElementById('signalsControlled').textContent = `${signalCount}/8`;
        
        if (signalCount >= 8) {
            clearInterval(state.greenCorridorTimer);
            state.greenCorridorTimer = null;
        }
    }, 1500);
}

// Enhanced map with green corridor
function openMap() {
    const modal = document.getElementById('mapModal');
    const incident = state.selectedIncident;
    
    if (!incident) return;
    
    modal.classList.add('active');
    document.getElementById('mapTitle').textContent = incident.location;
    document.getElementById('mapStatus').innerHTML = 
        `<span class="severity-badge ${incident.severity}">${incident.severity}</span>`;
    
    // Initialize map
    if (!state.map) {
        state.map = L.map('map').setView([incident.lat, incident.lng], 14);
        
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: 19
        }).addTo(state.map);
    } else {
        state.map.setView([incident.lat, incident.lng], 14);
    }
    
    // Clear existing layers
    state.map.eachLayer(layer => {
        if (layer instanceof L.Marker || layer instanceof L.Polyline || layer instanceof L.Circle) {
            state.map.removeLayer(layer);
        }
    });
    
    // Add incident marker
    const redIcon = L.divIcon({
        className: 'custom-marker',
        html: '<div style="background: #DC2626; width: 28px; height: 28px; border-radius: 50%; border: 4px solid white; box-shadow: 0 2px 12px rgba(220, 38, 38, 0.6);"></div>',
        iconSize: [28, 28]
    });
    
    L.marker([incident.lat, incident.lng], { icon: redIcon })
        .addTo(state.map)
        .bindPopup(`<b>${incident.type}</b><br>${incident.location}`)
        .openPopup();
    
    // Ambulance starting position (hospital)
    const hospitalLat = 13.0650;
    const hospitalLng = 80.1900;
    
    const greenIcon = L.divIcon({
        className: 'custom-marker',
        html: '<div style="background: #10B981; width: 24px; height: 24px; border-radius: 50%; border: 3px solid white; box-shadow: 0 2px 12px rgba(16, 185, 129, 0.6); display: flex; align-items: center; justify-content: center; font-size: 12px;">🚑</div>',
        iconSize: [24, 24]
    });
    
    const ambulanceMarker = L.marker([hospitalLat, hospitalLng], { icon: greenIcon })
        .addTo(state.map)
        .bindPopup('Ambulance AMB-101');
    
    // Create route with waypoints (simulating traffic signals)
    const routePoints = [
        [hospitalLat, hospitalLng],
        [13.0700, 80.2000],
        [13.0750, 80.2050],
        [13.0800, 80.2080],
        [incident.lat, incident.lng]
    ];
    
    // Draw route
    const route = L.polyline(routePoints, {
        color: '#10B981',
        weight: 5,
        opacity: 0.8,
        dashArray: '10, 10'
    }).addTo(state.map);
    
    // Add traffic signal markers along route
    trafficSignals = [];
    const signalPositions = [
        [13.0700, 80.2000],
        [13.0750, 80.2050],
        [13.0800, 80.2080]
    ];
    
    signalPositions.forEach((pos, idx) => {
        const signalIcon = L.divIcon({
            className: 'traffic-signal',
            html: `<div id="signal-${idx}" style="background: #DC2626; width: 16px; height: 16px; border-radius: 50%; border: 2px solid white; box-shadow: 0 0 10px rgba(220, 38, 38, 0.8); transition: all 0.5s;"></div>`,
            iconSize: [16, 16]
        });
        
        const signal = L.marker(pos, { icon: signalIcon }).addTo(state.map);
        trafficSignals.push({ marker: signal, element: null });
    });
    
    // Fit map to show entire route
    state.map.fitBounds(route.getBounds(), { padding: [50, 50] });
    
    // Animate ambulance and green corridor
    animateAmbulanceWithGreenCorridor(ambulanceMarker, routePoints);
    
    // Update unit info
    document.getElementById('unitInfo').innerHTML = `
        <div class="data-row">
            <span class="data-label">Unit ID</span>
            <span class="data-value">AMB-101</span>
        </div>
        <div class="data-row">
            <span class="data-label">Status</span>
            <span class="data-value" style="color: #10B981;">EN ROUTE</span>
        </div>
        <div class="data-row">
            <span class="data-label">Distance</span>
            <span class="data-value">3.2 km</span>
        </div>
        <div class="data-row">
            <span class="data-label">ETA</span>
            <span class="data-value" id="mapETA">6:00</span>
        </div>
        <div class="data-row">
            <span class="data-label">Green Corridor</span>
            <span class="data-value" style="color: #10B981;">ACTIVE</span>
        </div>
    `;
}

function animateAmbulanceWithGreenCorridor(marker, routePoints) {
    let progress = 0;
    const duration = 20000; // 20 seconds
    const startTime = Date.now();
    let currentSegment = 0;
    
    function update() {
        const elapsed = Date.now() - startTime;
        progress = Math.min(elapsed / duration, 1);
        
        // Calculate position along route
        const totalSegments = routePoints.length - 1;
        const segmentProgress = progress * totalSegments;
        currentSegment = Math.floor(segmentProgress);
        const segmentFraction = segmentProgress - currentSegment;
        
        if (currentSegment < totalSegments) {
            const start = routePoints[currentSegment];
            const end = routePoints[currentSegment + 1];
            
            const lat = start[0] + (end[0] - start[0]) * segmentFraction;
            const lng = start[1] + (end[1] - start[1]) * segmentFraction;
            
            marker.setLatLng([lat, lng]);
            
            // Turn signals green as ambulance approaches
            if (currentSegment > 0 && currentSegment <= trafficSignals.length) {
                const signalIdx = currentSegment - 1;
                setTimeout(() => {
                    const signalElement = document.getElementById(`signal-${signalIdx}`);
                    if (signalElement) {
                        signalElement.style.background = '#10B981';
                        signalElement.style.boxShadow = '0 0 15px rgba(16, 185, 129, 0.9)';
                    }
                }, 0);
            }
            
            // Update ETA
            const remainingTime = Math.ceil((1 - progress) * 6 * 60); // 6 minutes total
            const mins = Math.floor(remainingTime / 60);
            const secs = remainingTime % 60;
            const etaElement = document.getElementById('mapETA');
            if (etaElement) {
                etaElement.textContent = `${mins}:${String(secs).padStart(2, '0')}`;
            }
        }
        
        if (progress < 1) {
            requestAnimationFrame(update);
        } else {
            // Arrived
            const etaElement = document.getElementById('mapETA');
            if (etaElement) {
                etaElement.textContent = 'ARRIVED';
                etaElement.style.color = '#10B981';
            }
        }
    }
    
    update();
}

// Mass Emergency Simulation
function simulateMassEmergency() {
    const panel = document.getElementById('massEmergencyPanel');
    panel.style.display = 'block';
    
    // Add live updates
    const t1 = setTimeout(() => {
        addEmergencyUpdate('14:30', 'Fire reported on 8th floor of T. Nagar Commercial Complex');
    }, 1000);
    state.simulationTimers.push(t1);
    
    const t2 = setTimeout(() => {
        addEmergencyUpdate('14:31', 'Fire spreading to adjacent floors. Evacuation initiated.');
    }, 3000);
    state.simulationTimers.push(t2);
    
    const t3 = setTimeout(() => {
        addEmergencyUpdate('14:32', '12 fire units dispatched. Ambulances on standby.');
    }, 5000);
    state.simulationTimers.push(t3);
    
    const t4 = setTimeout(() => {
        addEmergencyUpdate('14:33', 'Estimated 150+ people in building. Rescue operations underway.');
    }, 7000);
    state.simulationTimers.push(t4);
    
    const t5 = setTimeout(() => {
        addEmergencyUpdate('14:34', 'Need more information about trapped individuals and building layout.');
    }, 9000);
    state.simulationTimers.push(t5);
}

function addEmergencyUpdate(time, text) {
    const updatesList = document.getElementById('updatesList');
    const updateDiv = document.createElement('div');
    updateDiv.className = 'update-item';
    
    updateDiv.innerHTML = `
        <div class="update-time">${time}</div>
        <div class="update-text">${text}</div>
    `;
    
    updatesList.appendChild(updateDiv);
    updatesList.scrollTop = updatesList.scrollHeight;
}

function startCallback() {
    const callbackInterface = document.getElementById('callbackInterface');
    const callbackBtn = document.getElementById('callbackBtn');
    
    callbackBtn.style.display = 'none';
    callbackInterface.style.display = 'block';
    
    // Start callback timer
    state.callbackSeconds = 0;
    state.callbackTimer = setInterval(() => {
        state.callbackSeconds++;
        const mins = Math.floor(state.callbackSeconds / 60).toString().padStart(2, '0');
        const secs = (state.callbackSeconds % 60).toString().padStart(2, '0');
        document.getElementById('callbackTimer').textContent = `${mins}:${secs}`;
    }, 1000);
    
    // Simulate callback conversation
    simulateCallbackConversation();
}

function simulateCallbackConversation() {
    const t1 = setTimeout(() => {
        addCallbackMessage('system', 'Connected to Building Security Officer...');
    }, 500);
    state.simulationTimers.push(t1);
    
    const t2 = setTimeout(() => {
        addCallbackMessage('officer', 'Sir, fire started in server room on 8th floor. Smoke spreading fast!');
    }, 2000);
    state.simulationTimers.push(t2);
    
    const t3 = setTimeout(() => {
        addCallbackMessage('system', 'How many people are still inside?');
    }, 4000);
    state.simulationTimers.push(t3);
    
    const t4 = setTimeout(() => {
        addCallbackMessage('officer', 'Around 80-100 people on floors 9 to 15. Stairwell A is blocked by smoke. Using Stairwell B for evacuation.');
    }, 6000);
    state.simulationTimers.push(t4);
    
    const t5 = setTimeout(() => {
        addCallbackMessage('system', 'Any critical medical cases?');
    }, 8500);
    state.simulationTimers.push(t5);
    
    const t6 = setTimeout(() => {
        addCallbackMessage('officer', 'Yes sir, 3 elderly people on 12th floor having breathing problems. Need immediate medical attention!');
    }, 10500);
    state.simulationTimers.push(t6);
    
    const t7 = setTimeout(() => {
        addCallbackMessage('system', 'Understood. Prioritizing medical evacuation. Keep evacuating through Stairwell B. Help is on the way.');
    }, 13000);
    state.simulationTimers.push(t7);
    
    const t8 = setTimeout(() => {
        addEmergencyUpdate('14:36', 'CRITICAL: 3 elderly patients on 12th floor need immediate medical evacuation');
    }, 14000);
    state.simulationTimers.push(t8);
    
    const t9 = setTimeout(() => {
        addEmergencyUpdate('14:37', 'Helicopter rescue team dispatched for rooftop evacuation');
    }, 16000);
    state.simulationTimers.push(t9);
}

function addCallbackMessage(type, text) {
    const messages = document.getElementById('callbackMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `callback-message ${type}`;
    
    messageDiv.innerHTML = `
        <div class="message-label">${type === 'officer' ? 'Security Officer' : 'Command Center'}</div>
        <div class="message-text">${text}</div>
    `;
    
    messages.appendChild(messageDiv);
    messages.scrollTop = messages.scrollHeight;
}

function endCallback() {
    if (state.callbackTimer) {
        clearInterval(state.callbackTimer);
        state.callbackTimer = null;
    }
    
    const callbackInterface = document.getElementById('callbackInterface');
    const callbackBtn = document.getElementById('callbackBtn');
    
    callbackInterface.style.display = 'none';
    callbackBtn.style.display = 'block';
    
    document.getElementById('callbackMessages').innerHTML = '';
    
    addEmergencyUpdate('14:38', 'Call ended. Information received and logged.');
}

// Start
init();
