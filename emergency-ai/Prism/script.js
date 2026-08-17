// State Management
const state = {
    simulationMode: false,
    selectedIncident: null,
    incidents: [],
    units: [],
    signals: [],
    routes: [],
    systemBooted: false,
    simulationStep: 0,
    mapZoom: 1,
    mapOffsetX: 0,
    mapOffsetY: 0,
    targetZoom: 1,
    targetOffsetX: 0,
    targetOffsetY: 0
};

// Sample Data
const sampleIncidents = [
    {
        id: 'INC-2026-0412',
        type: 'TRAFFIC ACCIDENT',
        severity: 'critical',
        location: 'Anna Salai Junction, T. Nagar',
        lat: 13.0418,
        lng: 80.2341,
        time: '14:18:32',
        confidence: 0.94,
        status: 'active',
        sourceTypes: ['voice', 'text', 'image'],
        sources: [
            {
                type: 'Voice Call',
                time: '14:18:12',
                language: 'Tamil',
                original: 'அண்ணா சாலையில் பெரிய விபத்து நடந்துள்ளது, இரண்டு வாகனங்கள் மோதியுள்ளன',
                interpreted: 'Major accident occurred on Anna Salai, two vehicles collided'
            },
            {
                type: 'SMS',
                time: '14:18:28',
                language: 'Tanglish',
                original: 'Anna salai la accident achu bro, traffic jam, ambulance venum',
                interpreted: 'Accident on Anna Salai causing traffic congestion, ambulance needed'
            },
            {
                type: 'Image Analysis',
                time: '14:18:35',
                language: 'System',
                original: '[Image uploaded by witness]',
                interpreted: 'Visual confirmation: Vehicle damage detected, debris on road'
            }
        ],
        details: {
            vehiclesInvolved: '2 vehicles',
            injuries: 'Multiple casualties reported',
            trafficImpact: 'Severe congestion',
            estimatedClearance: '45 minutes',
            peopleAffected: '4 injured',
            riskLevel: 'HIGH'
        }
    },
    {
        id: 'INC-2026-0411',
        type: 'MEDICAL EMERGENCY',
        severity: 'high',
        location: 'Adyar Cancer Institute',
        lat: 13.0067,
        lng: 80.2548,
        time: '14:15:18',
        confidence: 0.89,
        status: 'active',
        sourceTypes: ['text'],
        sources: [
            {
                type: 'Mobile App',
                time: '14:15:18',
                language: 'English',
                original: 'Patient critical condition, immediate ambulance needed at Adyar Cancer Institute',
                interpreted: 'Critical patient requiring immediate ambulance dispatch'
            }
        ],
        details: {
            patientCondition: 'Critical',
            requiredUnit: 'Advanced Life Support',
            priority: 'P1 - Immediate',
            peopleAffected: '1 critical',
            riskLevel: 'HIGH'
        }
    },
    {
        id: 'INC-2026-0410',
        type: 'FIRE INCIDENT',
        severity: 'critical',
        location: 'Pondy Bazaar Commercial Complex',
        lat: 13.0475,
        lng: 80.2379,
        time: '14:12:45',
        confidence: 0.97,
        status: 'active',
        sourceTypes: ['image', 'voice', 'text'],
        sources: [
            {
                type: 'Image Analysis',
                time: '14:12:45',
                language: 'System',
                original: '[Image uploaded]',
                interpreted: 'Smoke and flames detected in commercial building, 3rd floor'
            },
            {
                type: 'Voice Call',
                time: '14:12:52',
                language: 'Tamil',
                original: 'பொண்டி பஜாரில் தீ விபத்து, மூன்றாவது மாடியில் புகை வருகிறது',
                interpreted: 'Fire incident at Pondy Bazaar, smoke coming from 3rd floor'
            }
        ],
        details: {
            buildingType: 'Commercial Complex',
            floorAffected: '3rd Floor',
            evacuationStatus: 'In Progress',
            fireUnitsDispatched: '3 units',
            peopleAffected: '20+ evacuated',
            riskLevel: 'CRITICAL'
        }
    },
    {
        id: 'INC-2026-0409',
        type: 'ROAD BLOCKAGE',
        severity: 'medium',
        location: 'Mount Road near Spencer Plaza',
        lat: 13.0609,
        lng: 80.2626,
        time: '14:08:22',
        confidence: 0.82,
        status: 'active',
        sourceTypes: ['text'],
        sources: [
            {
                type: 'Traffic Camera',
                time: '14:08:22',
                language: 'System',
                original: 'Automated detection: Vehicle breakdown',
                interpreted: 'Vehicle breakdown causing lane blockage'
            }
        ],
        details: {
            blockageType: 'Vehicle Breakdown',
            lanesAffected: '1 of 3 lanes',
            trafficFlow: 'Moderate impact',
            peopleAffected: 'N/A',
            riskLevel: 'MEDIUM'
        }
    },
    {
        id: 'INC-2026-0408',
        type: 'MEDICAL EMERGENCY',
        severity: 'medium',
        location: 'Nungambakkam Residential Area',
        lat: 13.0569,
        lng: 80.2425,
        time: '14:05:10',
        confidence: 0.91,
        status: 'resolved',
        sourceTypes: ['voice'],
        sources: [
            {
                type: 'Voice Call',
                time: '14:05:10',
                language: 'Tanglish',
                original: 'Nungambakkam la oru patient ku chest pain, ambulance send pannunga',
                interpreted: 'Patient with chest pain in Nungambakkam, ambulance requested'
            }
        ],
        details: {
            patientCondition: 'Stable',
            requiredUnit: 'Basic Life Support',
            priority: 'P2 - Urgent',
            peopleAffected: '1 patient',
            riskLevel: 'MEDIUM'
        }
    }
];

const sampleUnits = [
    { id: 'AMB-101', status: 'enroute', distance: '2.3 km', incident: 'INC-2026-0412' },
    { id: 'AMB-205', status: 'dispatched', distance: '4.1 km', incident: 'INC-2026-0411' },
    { id: 'FIRE-03', status: 'arrived', distance: '0 km', incident: 'INC-2026-0410' }
];

const sampleSignals = [
    { name: 'Anna Salai-1', state: 'green', timer: '45s', active: true },
    { name: 'T.Nagar-2', state: 'green', timer: '38s', active: true },
    { name: 'Pondy-3', state: 'red', timer: '12s', active: false },
    { name: 'Nandanam-4', state: 'green', timer: '52s', active: true },
    { name: 'Saidapet-5', state: 'red', timer: '8s', active: false }
];

// Initialize
function init() {
    // Start boot sequence
    bootSystem();
}

// Boot Sequence
function bootSystem() {
    const bootMessages = [
        { text: 'CONNECTING INCIDENT STREAM...', status: 'CONNECTING...' },
        { text: 'LOADING TRAFFIC GRID...', status: 'LOADING...' },
        { text: 'AI MULTILINGUAL ENGINE ACTIVE', status: 'ACTIVATING...' },
        { text: 'SYSTEM READY', status: 'READY' }
    ];
    
    const bootSequence = document.getElementById('bootSequence');
    const statusEl = document.getElementById('entryStatus');
    let delay = 0;
    
    bootMessages.forEach((message, index) => {
        setTimeout(() => {
            // Update status text smoothly
            statusEl.style.opacity = '0';
            setTimeout(() => {
                statusEl.textContent = message.status;
                statusEl.style.opacity = '0.7';
            }, 150);
            
            // Add boot line
            const line = document.createElement('div');
            line.className = 'boot-line';
            line.textContent = message.text;
            line.style.animationDelay = '0s';
            bootSequence.appendChild(line);
            
            // Remove old lines to keep it clean
            if (bootSequence.children.length > 3) {
                const firstChild = bootSequence.firstChild;
                firstChild.style.opacity = '0';
                setTimeout(() => firstChild.remove(), 300);
            }
            
            // After last message, trigger split
            if (index === bootMessages.length - 1) {
                setTimeout(() => {
                    splitScreen();
                }, 600);
            }
        }, delay);
        delay += 650;
    });
}

// Split Screen Animation
function splitScreen() {
    const entryScreen = document.getElementById('entryScreen');
    const mainDashboard = document.getElementById('mainDashboard');
    
    entryScreen.classList.add('split');
    
    // Activate dashboard immediately so animations start
    setTimeout(() => {
        mainDashboard.classList.add('active');
        state.systemBooted = true;
        
        // Initialize dashboard
        state.incidents = [...sampleIncidents];
        state.units = [...sampleUnits];
        state.signals = [...sampleSignals];
        
        renderIncidents();
        renderUnits();
        renderSignals();
        initMap();
        updateTime();
        setInterval(updateTime, 1000);
        
        // Start continuous background updates
        startBackgroundUpdates();
        
        // Event Listeners
        document.getElementById('modeToggle').addEventListener('click', toggleMode);
        document.getElementById('insightsBtn').addEventListener('click', openInsights);
        document.getElementById('closeInsights').addEventListener('click', closeInsights);
        document.getElementById('backToMain').addEventListener('click', closeIncidentView);
        document.getElementById('callSimBtn').addEventListener('click', simulateCall);
        
        // Filter buttons
        document.querySelectorAll('.filter-btn').forEach(btn => {
            btn.addEventListener('click', (e) => filterIncidents(e.target.dataset.filter));
        });
        
        // Remove entry screen after animations complete
        setTimeout(() => {
            entryScreen.style.display = 'none';
        }, 1200);
    }, 400);
}

// Time Update
function updateTime() {
    const now = new Date();
    const timeStr = now.toTimeString().split(' ')[0];
    document.getElementById('currentTime').textContent = timeStr;
}

// Mode Toggle
function toggleMode() {
    state.simulationMode = !state.simulationMode;
    const toggle = document.getElementById('modeToggle');
    const modeText = document.getElementById('modeText');
    
    if (state.simulationMode) {
        toggle.classList.add('simulation');
        modeText.textContent = 'SIMULATION MODE';
        startSimulation();
    } else {
        toggle.classList.remove('simulation');
        modeText.textContent = 'LIVE MODE';
        stopSimulation();
    }
}

// Render Incidents
function renderIncidents() {
    const list = document.getElementById('incidentList');
    
    // Filter incidents
    let filteredIncidents = state.incidents;
    if (currentFilter === 'critical') {
        filteredIncidents = state.incidents.filter(i => i.severity === 'critical');
    } else if (currentFilter === 'active') {
        filteredIncidents = state.incidents.filter(i => i.status === 'active');
    } else if (currentFilter === 'resolved') {
        filteredIncidents = state.incidents.filter(i => i.status === 'resolved');
    }
    
    list.innerHTML = filteredIncidents.map((incident, index) => `
        <div class="incident-card ${incident.severity} ${state.selectedIncident?.id === incident.id ? 'selected' : ''} ${incident.isNew ? 'new-incident' : ''}" 
             data-id="${incident.id}" 
             onclick="selectIncident('${incident.id}')"
             style="animation-delay: ${index * 0.05}s">
            <div class="incident-header">
                <span class="incident-id">${incident.id}</span>
                <span class="severity-badge ${incident.severity}">${incident.severity.toUpperCase()}</span>
            </div>
            <div class="incident-type">${incident.type}</div>
            <div class="incident-location">${incident.location}</div>
            <div class="incident-meta">
                <span class="incident-time">${incident.time}</span>
                <div class="confidence-score">
                    <span>${Math.round(incident.confidence * 100)}%</span>
                    <div class="confidence-bar">
                        <div class="confidence-fill" style="width: ${incident.confidence * 100}%"></div>
                    </div>
                </div>
            </div>
            <div class="incident-source-icons">
                ${incident.sourceTypes.includes('voice') ? '<div class="source-icon voice" title="Voice">🎤</div>' : ''}
                ${incident.sourceTypes.includes('text') ? '<div class="source-icon text" title="Text">📝</div>' : ''}
                ${incident.sourceTypes.includes('image') ? '<div class="source-icon image" title="Image">📷</div>' : ''}
            </div>
        </div>
    `).join('');
    
    // Remove new flag after animation
    setTimeout(() => {
        state.incidents.forEach(i => i.isNew = false);
    }, 600);
}

// Select Incident
function selectIncident(id) {
    state.selectedIncident = state.incidents.find(i => i.id === id);
    
    // Check if we should open full-screen view
    if (state.selectedIncident && state.selectedIncident.severity === 'critical') {
        openIncidentView();
    } else {
        renderIncidents();
        renderIntelligence();
        renderRoutes();
        
        // Smooth zoom to incident
        if (state.selectedIncident) {
            const index = state.incidents.findIndex(i => i.id === id);
            state.targetZoom = 1.3;
            state.targetOffsetX = -index * 0.05;
            state.targetOffsetY = 0;
        } else {
            state.targetZoom = 1;
            state.targetOffsetX = 0;
            state.targetOffsetY = 0;
        }
        
        // Show alert for critical incidents
        if (state.selectedIncident && state.selectedIncident.severity === 'critical') {
            showAlert(`${state.selectedIncident.type} at ${state.selectedIncident.location}`);
        }
    }
}

// Render Intelligence Panel
function renderIntelligence() {
    const content = document.getElementById('intelContent');
    
    if (!state.selectedIncident) {
        content.innerHTML = `
            <div class="no-selection">
                <div class="no-selection-icon"></div>
                <p>SELECT INCIDENT TO VIEW DETAILS</p>
            </div>
        `;
        return;
    }
    
    const incident = state.selectedIncident;
    
    // Fade out, update, fade in
    content.style.opacity = '0';
    content.style.transform = 'translateY(10px)';
    
    setTimeout(() => {
        content.innerHTML = `
            <div class="intel-section">
                <h3>MULTILINGUAL INTELLIGENCE FUSION</h3>
                <div class="fusion-sources">
                    ${incident.sources.map((source, idx) => `
                        <div class="source-item" style="animation-delay: ${idx * 0.1}s">
                            <div class="source-header">
                                <span class="source-type">${source.type}</span>
                                <span class="source-time">${source.time}</span>
                            </div>
                            <div class="multilingual-input">
                                <div class="input-language">${source.language.toUpperCase()}</div>
                                <div class="input-original">${source.original}</div>
                                <div class="input-interpreted">→ ${source.interpreted}</div>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
            
            <div class="intel-section">
                <h3>EXTRACTED INTELLIGENCE</h3>
                <div class="data-grid">
                    ${Object.entries(incident.details).map(([key, value], idx) => `
                        <span class="data-label" style="animation-delay: ${idx * 0.05}s">${key.replace(/([A-Z])/g, ' $1').toUpperCase()}</span>
                        <span class="data-value" style="animation-delay: ${idx * 0.05}s">${value}</span>
                    `).join('')}
                </div>
            </div>
            
            ${incident.type === 'FIRE INCIDENT' ? `
                <div class="intel-section">
                    <h3>IMAGE ANALYSIS</h3>
                    <div class="image-analysis">
                        <div class="analysis-tag">
                            <span class="tag-label">Smoke Detected</span>
                            <span class="tag-confidence">97%</span>
                        </div>
                        <div class="analysis-tag">
                            <span class="tag-label">Flames Visible</span>
                            <span class="tag-confidence">89%</span>
                        </div>
                        <div class="analysis-tag">
                            <span class="tag-label">Building Structure</span>
                            <span class="tag-confidence">94%</span>
                        </div>
                        <div class="analysis-tag">
                            <span class="tag-label">People Present</span>
                            <span class="tag-confidence">76%</span>
                        </div>
                    </div>
                </div>
            ` : ''}
            
            ${incident.type === 'TRAFFIC ACCIDENT' ? `
                <div class="intel-section">
                    <h3>IMAGE ANALYSIS</h3>
                    <div class="image-analysis">
                        <div class="analysis-tag">
                            <span class="tag-label">Vehicle Damage</span>
                            <span class="tag-confidence">95%</span>
                        </div>
                        <div class="analysis-tag">
                            <span class="tag-label">Road Debris</span>
                            <span class="tag-confidence">88%</span>
                        </div>
                        <div class="analysis-tag">
                            <span class="tag-label">Traffic Blockage</span>
                            <span class="tag-confidence">92%</span>
                        </div>
                        <div class="analysis-tag">
                            <span class="tag-label">Emergency Response</span>
                            <span class="tag-confidence">100%</span>
                        </div>
                    </div>
                </div>
            ` : ''}
        `;
        
        content.style.transition = 'opacity 0.4s ease-out, transform 0.4s ease-out';
        content.style.opacity = '1';
        content.style.transform = 'translateY(0)';
    }, 200);
}

// Render Routes
function renderRoutes() {
    const display = document.getElementById('routeDisplay');
    
    if (!state.selectedIncident) {
        display.innerHTML = '<div class="route-placeholder">NO ACTIVE ROUTE</div>';
        return;
    }
    
    display.innerHTML = `
        <div class="route-item primary">
            <div class="route-info">
                <span class="route-name">PRIMARY ROUTE (OPTIMIZED)</span>
                <span class="route-details">Via Anna Salai → Nandanam → Adyar</span>
            </div>
            <span class="route-eta">4:12</span>
        </div>
        <div class="route-item">
            <div class="route-info">
                <span class="route-name">ALTERNATE ROUTE</span>
                <span class="route-details">Via Mount Road → Teynampet → Adyar</span>
            </div>
            <span class="route-eta">6:45</span>
        </div>
    `;
}

// Render Units
function renderUnits() {
    const list = document.getElementById('unitList');
    list.innerHTML = state.units.map(unit => `
        <div class="unit-card">
            <div class="unit-info">
                <span class="unit-id">${unit.id}</span>
                <span class="unit-status ${unit.status}">${unit.status.toUpperCase()}</span>
            </div>
            <span class="unit-distance">${unit.distance}</span>
        </div>
    `).join('');
}

// Render Signals
function renderSignals() {
    const timeline = document.getElementById('signalTimeline');
    timeline.innerHTML = state.signals.map(signal => `
        <div class="signal-node ${signal.active ? 'active' : ''}">
            <div class="signal-indicator ${signal.state}"></div>
            <span class="signal-name">${signal.name}</span>
            <span class="signal-timer">${signal.timer}</span>
        </div>
    `).join('');
}

// Show Alert
function showAlert(message) {
    const banner = document.getElementById('alertBanner');
    const messageEl = banner.querySelector('.alert-message');
    messageEl.textContent = message;
    banner.style.display = 'flex';
    banner.classList.remove('hiding');
    
    setTimeout(() => {
        banner.classList.add('hiding');
        setTimeout(() => {
            banner.style.display = 'none';
        }, 300);
    }, 4000);
}

// Map Rendering
let canvas, ctx;
let mapMarkers = [];
let animationFrame;
let mapRevealProgress = 0;
let routeDrawProgress = 0;
let markerRevealProgress = 0;

function initMap() {
    canvas = document.getElementById('mapCanvas');
    ctx = canvas.getContext('2d');
    
    function resize() {
        canvas.width = canvas.offsetWidth;
        canvas.height = canvas.offsetHeight;
        drawMap();
    }
    
    window.addEventListener('resize', resize);
    resize();
    
    // Start synchronized reveal animation
    animateMapReveal();
}

function animateMapReveal() {
    const startTime = Date.now();
    const mapDuration = 800;
    const routeDuration = 1000;
    const markerDuration = 600;
    
    function reveal() {
        const elapsed = Date.now() - startTime;
        
        // Map fades in first
        mapRevealProgress = Math.min(elapsed / mapDuration, 1);
        
        // Routes start drawing slightly after map begins
        if (elapsed > 200) {
            routeDrawProgress = Math.min((elapsed - 200) / routeDuration, 1);
        }
        
        // Markers appear after routes start
        if (elapsed > 400) {
            markerRevealProgress = Math.min((elapsed - 400) / markerDuration, 1);
        }
        
        if (elapsed < mapDuration + 400) {
            requestAnimationFrame(reveal);
        }
    }
    
    reveal();
}

function drawMap() {
    if (!ctx) return;
    
    const w = canvas.width;
    const h = canvas.height;
    
    // Smooth zoom interpolation
    state.mapZoom += (state.targetZoom - state.mapZoom) * 0.1;
    state.mapOffsetX += (state.targetOffsetX - state.mapOffsetX) * 0.1;
    state.mapOffsetY += (state.targetOffsetY - state.mapOffsetY) * 0.1;
    
    // Clear
    ctx.fillStyle = '#0B0F14';
    ctx.fillRect(0, 0, w, h);
    
    // Apply zoom and offset
    ctx.save();
    ctx.translate(w / 2, h / 2);
    ctx.scale(state.mapZoom, state.mapZoom);
    ctx.translate(-w / 2 + state.mapOffsetX * w, -h / 2 + state.mapOffsetY * h);
    
    // Apply reveal progress
    const revealAlpha = mapRevealProgress;
    
    // Draw map contours (simplified) with reveal
    ctx.strokeStyle = `rgba(55, 65, 81, ${0.3 * revealAlpha})`;
    ctx.lineWidth = 1;
    
    // Draw road network
    ctx.beginPath();
    ctx.moveTo(w * 0.2, h * 0.3);
    ctx.lineTo(w * 0.8, h * 0.3);
    ctx.moveTo(w * 0.5, h * 0.1);
    ctx.lineTo(w * 0.5, h * 0.9);
    ctx.moveTo(w * 0.3, h * 0.5);
    ctx.lineTo(w * 0.7, h * 0.5);
    ctx.moveTo(w * 0.4, h * 0.2);
    ctx.lineTo(w * 0.6, h * 0.7);
    ctx.stroke();
    
    // Draw traffic congestion zones (if simulation active)
    if (simulationAnimations.greenCorridorActive) {
        const clearProgress = simulationAnimations.vehiclePosition;
        
        // Red zones ahead (clearing)
        ctx.fillStyle = `rgba(239, 68, 68, ${0.2 * (1 - clearProgress)})`;
        ctx.beginPath();
        ctx.arc(w * 0.4, h * 0.4, 60, 0, Math.PI * 2);
        ctx.fill();
        
        // Green cleared zones
        ctx.fillStyle = `rgba(16, 185, 129, ${0.15 * clearProgress})`;
        ctx.beginPath();
        ctx.arc(w * 0.4, h * 0.4, 60, 0, Math.PI * 2);
        ctx.fill();
    }
    
    // Draw incident markers with smooth reveal
    state.incidents.forEach((incident, i) => {
        const markerDelay = i * 0.1;
        const markerProgress = Math.max(0, Math.min(1, (markerRevealProgress - markerDelay) / 0.4));
        
        if (markerProgress <= 0) return;
        
        const x = w * 0.3 + (i * w * 0.12);
        const y = h * 0.4 + (Math.sin(i) * h * 0.15);
        
        const color = incident.severity === 'critical' ? '#EF4444' : 
                     incident.severity === 'high' ? '#F59E0B' : '#06B6D4';
        
        // Pulsing effect
        const pulse = Math.sin(Date.now() / 500 + i) * 0.3 + 0.7;
        
        // Scale and opacity based on reveal progress
        const scale = markerProgress;
        const opacity = markerProgress;
        
        // Outer glow
        ctx.globalAlpha = opacity * 0.3;
        ctx.beginPath();
        ctx.arc(x, y, 15 * pulse * scale, 0, Math.PI * 2);
        ctx.fillStyle = color;
        ctx.fill();
        
        // Inner marker
        ctx.globalAlpha = opacity;
        ctx.beginPath();
        ctx.arc(x, y, 8 * scale, 0, Math.PI * 2);
        ctx.fillStyle = color;
        ctx.fill();
        
        ctx.globalAlpha = 1;
        
        // Highlight selected
        if (state.selectedIncident?.id === incident.id) {
            ctx.strokeStyle = color;
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.arc(x, y, 20, 0, Math.PI * 2);
            ctx.stroke();
            
            // Ripple effect
            const ripple = (Date.now() % 2000) / 2000;
            ctx.beginPath();
            ctx.arc(x, y, 20 + ripple * 30, 0, Math.PI * 2);
            ctx.strokeStyle = color + Math.floor((1 - ripple) * 255).toString(16).padStart(2, '0');
            ctx.lineWidth = 2;
            ctx.stroke();
        }
    });
    
    // Draw routes if incident selected
    if ((state.selectedIncident || simulationAnimations.greenCorridorActive) && routeDrawProgress > 0) {
        // Calculate route path points
        const pathLength = routeDrawProgress;
        
        // Animated route line with progressive drawing
        const dashOffset = (Date.now() / 20) % 20;
        ctx.strokeStyle = '#10B981';
        ctx.lineWidth = 4;
        ctx.setLineDash([10, 10]);
        ctx.lineDashOffset = -dashOffset;
        
        // Draw route path progressively
        ctx.beginPath();
        ctx.moveTo(w * 0.2, h * 0.7);
        
        const endX = w * 0.2 + (w * 0.25 * pathLength);
        const endY = h * 0.7 - (h * 0.28 * pathLength);
        const cpX = w * 0.35;
        const cpY = h * 0.55;
        
        // Draw partial curve based on progress
        if (pathLength < 1) {
            const t = pathLength;
            const x = (1-t)*(1-t)*(w*0.2) + 2*(1-t)*t*cpX + t*t*(w*0.45);
            const y = (1-t)*(1-t)*(h*0.7) + 2*(1-t)*t*cpY + t*t*(h*0.42);
            ctx.quadraticCurveTo(cpX, cpY, x, y);
        } else {
            ctx.quadraticCurveTo(cpX, cpY, w * 0.45, h * 0.42);
        }
        
        ctx.stroke();
        
        // Glow effect
        ctx.strokeStyle = 'rgba(16, 185, 129, 0.3)';
        ctx.lineWidth = 8;
        ctx.stroke();
        
        ctx.setLineDash([]);
        
        // Animated vehicle
        let t = simulationAnimations.greenCorridorActive ? 
                simulationAnimations.vehiclePosition : 
                ((Date.now() % 4000) / 4000);
        
        // Only show vehicle if route is drawn enough
        if (t <= routeDrawProgress) {
            // Calculate position along curve
            const vx = w * 0.2 + (w * 0.25 * t);
            const vy = h * 0.7 - (h * 0.28 * t);
            
            // Vehicle marker
            ctx.beginPath();
            ctx.arc(vx, vy, 8, 0, Math.PI * 2);
            ctx.fillStyle = '#10B981';
            ctx.fill();
            
            // Vehicle glow
            ctx.beginPath();
            ctx.arc(vx, vy, 16, 0, Math.PI * 2);
            ctx.strokeStyle = '#10B981';
            ctx.lineWidth = 2;
            ctx.stroke();
            
            // Direction indicator
            ctx.beginPath();
            ctx.moveTo(vx, vy - 12);
            ctx.lineTo(vx - 6, vy - 20);
            ctx.lineTo(vx + 6, vy - 20);
            ctx.closePath();
            ctx.fillStyle = '#10B981';
            ctx.fill();
        }
        
        // Green corridor label
        if (simulationAnimations.greenCorridorActive) {
            ctx.font = '600 12px Inter';
            ctx.fillStyle = '#10B981';
            ctx.textAlign = 'center';
            ctx.fillText('GREEN CORRIDOR ACTIVE', w * 0.5, h * 0.15);
            
            // Draw signal nodes along route
            const signalPositions = [0.2, 0.4, 0.6, 0.8];
            signalPositions.forEach((pos, idx) => {
                if (pos <= t + 0.1 && pos <= routeDrawProgress) {
                    const sx = w * 0.2 + (w * 0.25 * pos);
                    const sy = h * 0.7 - (h * 0.28 * pos);
                    
                    // Green signal indicator
                    ctx.beginPath();
                    ctx.arc(sx, sy - 30, 6, 0, Math.PI * 2);
                    ctx.fillStyle = '#10B981';
                    ctx.fill();
                    
                    ctx.beginPath();
                    ctx.arc(sx, sy - 30, 10, 0, Math.PI * 2);
                    ctx.strokeStyle = '#10B981';
                    ctx.lineWidth = 2;
                    ctx.stroke();
                }
            });
        }
    }
    
    ctx.restore();
    
    animationFrame = requestAnimationFrame(drawMap);
}

function updateMap() {
    // Map updates handled in drawMap animation loop
}

// Simulation
let simulationInterval;
let simulationAnimations = {
    vehiclePosition: 0,
    greenCorridorActive: false,
    currentIncident: null
};

function startSimulation() {
    state.simulationStep = 0;
    simulationAnimations.vehiclePosition = 0;
    simulationAnimations.greenCorridorActive = false;
    
    // Create a dramatic simulation sequence
    const simulationSequence = [
        { time: 0, action: 'createIncident' },
        { time: 2000, action: 'fuseSources' },
        { time: 4000, action: 'dispatchAmbulance' },
        { time: 5000, action: 'activateGreenCorridor' },
        { time: 8000, action: 'clearTraffic' },
        { time: 12000, action: 'arrival' }
    ];
    
    simulationSequence.forEach(step => {
        setTimeout(() => {
            executeSimulationStep(step.action);
        }, step.time);
    });
    
    // Continuous updates
    simulationInterval = setInterval(() => {
        updateSimulation();
    }, 100);
}

function executeSimulationStep(action) {
    switch(action) {
        case 'createIncident':
            createSimulatedIncident();
            break;
        case 'fuseSources':
            addFusionSources();
            break;
        case 'dispatchAmbulance':
            dispatchAmbulance();
            break;
        case 'activateGreenCorridor':
            activateGreenCorridor();
            break;
        case 'clearTraffic':
            clearTrafficZones();
            break;
        case 'arrival':
            ambulanceArrival();
            break;
    }
}

function createSimulatedIncident() {
    const newIncident = {
        id: 'INC-2026-SIM1',
        type: 'TRAFFIC ACCIDENT',
        severity: 'critical',
        location: 'Anna Nagar, Chennai',
        lat: 13.0850,
        lng: 80.2101,
        time: new Date().toTimeString().split(' ')[0],
        confidence: 0.87,
        isNew: true,
        status: 'active',
        sourceTypes: ['voice'],
        sources: [
            {
                type: 'Voice Call',
                time: new Date().toTimeString().split(' ')[0],
                language: 'Tanglish',
                original: 'anna nagar la accident, two car collision',
                interpreted: 'Accident reported in Anna Nagar, two vehicle collision'
            }
        ],
        details: {
            vehiclesInvolved: '2 vehicles',
            injuries: 'Casualties reported',
            trafficImpact: 'Severe',
            status: 'Active',
            peopleAffected: '3 injured',
            riskLevel: 'HIGH'
        }
    };
    
    state.incidents.unshift(newIncident);
    if (state.incidents.length > 8) state.incidents.pop();
    renderIncidents();
    
    simulationAnimations.currentIncident = newIncident;
    
    showAlert('NEW CRITICAL INCIDENT: Accident in Anna Nagar');
    
    // Auto-select after brief delay
    setTimeout(() => {
        selectIncident(newIncident.id);
    }, 1000);
}

function addFusionSources() {
    if (!simulationAnimations.currentIncident) return;
    
    const incident = state.incidents.find(i => i.id === simulationAnimations.currentIncident.id);
    if (incident) {
        incident.sourceTypes.push('text', 'image');
        incident.sources.push(
            {
                type: 'SMS',
                time: new Date().toTimeString().split(' ')[0],
                language: 'Tamil',
                original: 'அண்ணா நகரில் விபத்து, போக்குவரத்து நெரிசல்',
                interpreted: 'Accident confirmed in Anna Nagar with traffic congestion'
            },
            {
                type: 'Image Analysis',
                time: new Date().toTimeString().split(' ')[0],
                language: 'System',
                original: '[Automated Detection]',
                interpreted: 'Visual confirmation: 2 vehicles collision detected, road debris present'
            }
        );
        incident.confidence = 0.96;
        
        if (state.selectedIncident?.id === incident.id) {
            renderIntelligence();
        }
        renderIncidents();
    }
}

function dispatchAmbulance() {
    const newUnit = {
        id: 'AMB-SIM1',
        status: 'dispatched',
        distance: '5.2 km',
        incident: 'INC-2026-SIM1'
    };
    
    state.units.unshift(newUnit);
    if (state.units.length > 5) state.units.pop();
    renderUnits();
    
    setTimeout(() => {
        newUnit.status = 'enroute';
        renderUnits();
    }, 1000);
}

function activateGreenCorridor() {
    simulationAnimations.greenCorridorActive = true;
    showAlert('GREEN CORRIDOR ACTIVATED - Emergency Route Cleared');
    
    // Turn signals green progressively
    state.signals.forEach((signal, index) => {
        setTimeout(() => {
            signal.state = 'green';
            signal.active = true;
            signal.timer = '60s';
            renderSignals();
        }, index * 400);
    });
}

function clearTrafficZones() {
    // Visual feedback on map
    showAlert('Traffic Clearance in Progress - ETA 3 minutes');
}

function ambulanceArrival() {
    const unit = state.units.find(u => u.id === 'AMB-SIM1');
    if (unit) {
        unit.status = 'arrived';
        unit.distance = '0 km';
        renderUnits();
    }
    
    showAlert('UNIT ARRIVED - Emergency Response Active');
    
    // Reset signals after arrival
    setTimeout(() => {
        simulationAnimations.greenCorridorActive = false;
        state.signals.forEach((signal, index) => {
            setTimeout(() => {
                signal.state = index % 2 === 0 ? 'green' : 'red';
                signal.active = false;
                renderSignals();
            }, index * 200);
        });
    }, 2000);
}

function updateSimulation() {
    if (!simulationAnimations.greenCorridorActive) return;
    
    // Animate vehicle movement
    simulationAnimations.vehiclePosition += 0.005;
    if (simulationAnimations.vehiclePosition > 1) {
        simulationAnimations.vehiclePosition = 1;
    }
    
    // Update unit distance
    const unit = state.units.find(u => u.id === 'AMB-SIM1' && u.status === 'enroute');
    if (unit) {
        const distance = 5.2 * (1 - simulationAnimations.vehiclePosition);
        unit.distance = distance.toFixed(1) + ' km';
        renderUnits();
    }
}

function stopSimulation() {
    if (simulationInterval) {
        clearInterval(simulationInterval);
    }
    simulationAnimations.vehiclePosition = 0;
    simulationAnimations.greenCorridorActive = false;
    simulationAnimations.currentIncident = null;
}

// Start
init();

// Strategic Insights
function openInsights() {
    const overlay = document.getElementById('insightsOverlay');
    overlay.classList.add('active');
    initCharts();
}

function closeInsights() {
    const overlay = document.getElementById('insightsOverlay');
    overlay.classList.remove('active');
}

// Full-Screen Incident View
let incidentMapCanvas, incidentMapCtx;
let incidentAnimationFrame;

function openIncidentView() {
    const view = document.getElementById('incidentView');
    const mainDashboard = document.getElementById('mainDashboard');
    const callSimBtn = document.getElementById('callSimBtn');
    
    view.classList.add('active');
    mainDashboard.style.opacity = '0';
    callSimBtn.style.display = 'flex';
    
    // Update header
    const incident = state.selectedIncident;
    document.getElementById('incidentViewTitle').textContent = 
        `${incident.type} - ${incident.location}`;
    
    // Render evidence
    renderEvidence();
    
    // Initialize large map
    initIncidentMap();
    
    // Update unit status
    updateUnitStatus();
}

function closeIncidentView() {
    const view = document.getElementById('incidentView');
    const mainDashboard = document.getElementById('mainDashboard');
    const callSimBtn = document.getElementById('callSimBtn');
    const callSim = document.getElementById('callSimulation');
    
    view.classList.remove('active');
    mainDashboard.style.opacity = '1';
    callSimBtn.style.display = 'none';
    callSim.style.display = 'none';
    
    if (incidentAnimationFrame) {
        cancelAnimationFrame(incidentAnimationFrame);
    }
    
    // Reset zoom
    state.targetZoom = 1;
    state.targetOffsetX = 0;
    state.targetOffsetY = 0;
}

function renderEvidence() {
    const content = document.getElementById('evidenceContent');
    const incident = state.selectedIncident;
    
    content.innerHTML = incident.sources.map((source, idx) => `
        <div class="evidence-item" style="animation-delay: ${idx * 0.1}s">
            <div class="evidence-header">
                <span class="evidence-type">${source.type}</span>
                <span class="evidence-time">${source.time}</span>
            </div>
            <div class="evidence-language">${source.language.toUpperCase()}</div>
            <div class="evidence-original">"${source.original}"</div>
            <div class="evidence-interpreted">→ ${source.interpreted}</div>
            ${source.type === 'Image Analysis' ? `
                <div class="evidence-image">
                    <div class="evidence-image-placeholder">
                        📷 IMAGE EVIDENCE
                    </div>
                    <div class="image-tags">
                        <span class="image-tag">VEHICLE DAMAGE</span>
                        <span class="image-tag">ROAD DEBRIS</span>
                        <span class="image-tag">TRAFFIC BLOCKAGE</span>
                    </div>
                </div>
            ` : ''}
        </div>
    `).join('');
}

function updateUnitStatus() {
    const content = document.getElementById('unitStatusContent');
    const unit = state.units.find(u => u.incident === state.selectedIncident.id);
    
    if (unit) {
        content.innerHTML = `
            <div class="unit-detail">
                <span class="unit-label">UNIT ID</span>
                <span class="unit-value">${unit.id}</span>
            </div>
            <div class="unit-detail">
                <span class="unit-label">STATUS</span>
                <span class="unit-value success">${unit.status.toUpperCase()}</span>
            </div>
            <div class="unit-detail">
                <span class="unit-label">DISTANCE</span>
                <span class="unit-value critical">${unit.distance}</span>
            </div>
            <div class="unit-detail">
                <span class="unit-label">ETA</span>
                <span class="unit-value">4:12</span>
            </div>
        `;
    }
}

function initIncidentMap() {
    incidentMapCanvas = document.getElementById('incidentMapCanvas');
    incidentMapCtx = incidentMapCanvas.getContext('2d');
    
    function resize() {
        incidentMapCanvas.width = incidentMapCanvas.offsetWidth;
        incidentMapCanvas.height = incidentMapCanvas.offsetHeight;
        drawIncidentMap();
    }
    
    window.addEventListener('resize', resize);
    resize();
}

function drawIncidentMap() {
    if (!incidentMapCtx) return;
    
    const w = incidentMapCanvas.width;
    const h = incidentMapCanvas.height;
    
    // Clear
    incidentMapCtx.fillStyle = '#0B0F14';
    incidentMapCtx.fillRect(0, 0, w, h);
    
    // Draw roads
    incidentMapCtx.strokeStyle = 'rgba(55, 65, 81, 0.4)';
    incidentMapCtx.lineWidth = 2;
    incidentMapCtx.beginPath();
    incidentMapCtx.moveTo(w * 0.2, h * 0.5);
    incidentMapCtx.lineTo(w * 0.8, h * 0.5);
    incidentMapCtx.moveTo(w * 0.5, h * 0.2);
    incidentMapCtx.lineTo(w * 0.5, h * 0.8);
    incidentMapCtx.stroke();
    
    // Draw incident marker (large, pulsing)
    const pulse = Math.sin(Date.now() / 400) * 0.3 + 0.7;
    const x = w * 0.6;
    const y = h * 0.4;
    
    // Outer glow
    incidentMapCtx.beginPath();
    incidentMapCtx.arc(x, y, 30 * pulse, 0, Math.PI * 2);
    incidentMapCtx.fillStyle = 'rgba(239, 68, 68, 0.2)';
    incidentMapCtx.fill();
    
    // Inner marker
    incidentMapCtx.beginPath();
    incidentMapCtx.arc(x, y, 15, 0, Math.PI * 2);
    incidentMapCtx.fillStyle = '#EF4444';
    incidentMapCtx.fill();
    
    // Draw route
    const t = (Date.now() % 5000) / 5000;
    incidentMapCtx.strokeStyle = '#10B981';
    incidentMapCtx.lineWidth = 4;
    incidentMapCtx.setLineDash([10, 10]);
    incidentMapCtx.lineDashOffset = -(Date.now() / 20) % 20;
    
    incidentMapCtx.beginPath();
    incidentMapCtx.moveTo(w * 0.2, h * 0.7);
    incidentMapCtx.quadraticCurveTo(w * 0.4, h * 0.5, x, y);
    incidentMapCtx.stroke();
    
    incidentMapCtx.setLineDash([]);
    
    // Draw ambulance
    const vx = w * 0.2 + (w * 0.4 * t);
    const vy = h * 0.7 - (h * 0.3 * t);
    
    incidentMapCtx.beginPath();
    incidentMapCtx.arc(vx, vy, 10, 0, Math.PI * 2);
    incidentMapCtx.fillStyle = '#10B981';
    incidentMapCtx.fill();
    
    incidentMapCtx.beginPath();
    incidentMapCtx.arc(vx, vy, 18, 0, Math.PI * 2);
    incidentMapCtx.strokeStyle = '#10B981';
    incidentMapCtx.lineWidth = 2;
    incidentMapCtx.stroke();
    
    incidentAnimationFrame = requestAnimationFrame(drawIncidentMap);
}

// Call Simulation
let callInterval;
let callDuration = 0;

function simulateCall() {
    const callSim = document.getElementById('callSimulation');
    const transcript = document.getElementById('callTranscript');
    const durationEl = document.getElementById('callDuration');
    
    callSim.style.display = 'block';
    transcript.innerHTML = '';
    callDuration = 0;
    
    // Update duration
    callInterval = setInterval(() => {
        callDuration++;
        const mins = Math.floor(callDuration / 60);
        const secs = callDuration % 60;
        durationEl.textContent = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
    }, 1000);
    
    // Simulate transcript
    const transcriptLines = [
        { time: '00:02', text: 'அண்ணா நகரில் விபத்து நடந்துள்ளது' },
        { time: '00:05', text: 'இரண்டு கார்கள் மோதியுள்ளன' },
        { time: '00:08', text: 'உடனடியாக ஆம்புலன்ஸ் தேவை' },
        { time: '00:11', text: 'மூன்று பேர் காயமடைந்துள்ளனர்' }
    ];
    
    transcriptLines.forEach((line, idx) => {
        setTimeout(() => {
            const lineEl = document.createElement('div');
            lineEl.className = 'transcript-line';
            lineEl.innerHTML = `
                <div class="transcript-time">${line.time}</div>
                <div>${line.text}</div>
            `;
            transcript.appendChild(lineEl);
        }, idx * 2000);
    });
    
    // Stop after last line
    setTimeout(() => {
        clearInterval(callInterval);
    }, transcriptLines.length * 2000 + 1000);
}

// Filter Incidents
let currentFilter = 'all';

function filterIncidents(filter) {
    currentFilter = filter;
    
    // Update button states
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.filter === filter);
    });
    
    renderIncidents();
}

// Initialize Charts
function initCharts() {
    // Historical Chart
    const historicalCanvas = document.getElementById('historicalChart');
    if (!historicalCanvas) return;
    
    const ctx = historicalCanvas.getContext('2d');
    const w = historicalCanvas.width = historicalCanvas.offsetWidth;
    const h = historicalCanvas.height = historicalCanvas.offsetHeight;
    
    // Simple bar chart
    const data = [45, 62, 38, 71, 55, 48, 67];
    const labels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    const max = Math.max(...data);
    const barWidth = w / (data.length * 2);
    const spacing = barWidth;
    
    ctx.fillStyle = '#374151';
    ctx.font = '10px Inter';
    
    data.forEach((value, i) => {
        const barHeight = (value / max) * (h - 30);
        const x = i * (barWidth + spacing) + spacing;
        const y = h - barHeight - 20;
        
        // Bar
        ctx.fillStyle = '#06B6D4';
        ctx.fillRect(x, y, barWidth, barHeight);
        
        // Label
        ctx.fillStyle = '#9CA3AF';
        ctx.textAlign = 'center';
        ctx.fillText(labels[i], x + barWidth / 2, h - 5);
    });
    
    // Trend Chart
    const trendCanvas = document.getElementById('trendChart');
    if (!trendCanvas) return;
    
    const ctx2 = trendCanvas.getContext('2d');
    const w2 = trendCanvas.width = trendCanvas.offsetWidth;
    const h2 = trendCanvas.height = trendCanvas.offsetHeight;
    
    // Simple line chart
    const trendData = [30, 35, 28, 42, 38, 45, 40, 48, 52, 47];
    const maxTrend = Math.max(...trendData);
    const stepX = w2 / (trendData.length - 1);
    
    ctx2.strokeStyle = '#10B981';
    ctx2.lineWidth = 2;
    ctx2.beginPath();
    
    trendData.forEach((value, i) => {
        const x = i * stepX;
        const y = h2 - (value / maxTrend) * (h2 - 20) - 10;
        
        if (i === 0) {
            ctx2.moveTo(x, y);
        } else {
            ctx2.lineTo(x, y);
        }
        
        // Point
        ctx2.fillStyle = '#10B981';
        ctx2.beginPath();
        ctx2.arc(x, y, 3, 0, Math.PI * 2);
        ctx2.fill();
    });
    
    ctx2.strokeStyle = '#10B981';
    ctx2.stroke();
}

// Background Updates - Make dashboard feel alive
let backgroundUpdateInterval;

function startBackgroundUpdates() {
    backgroundUpdateInterval = setInterval(() => {
        if (!state.simulationMode) {
            // Update signal timers
            state.signals.forEach(signal => {
                const current = parseInt(signal.timer);
                if (current > 0) {
                    signal.timer = (current - 1) + 's';
                } else {
                    signal.state = signal.state === 'green' ? 'red' : 'green';
                    signal.timer = (25 + Math.floor(Math.random() * 35)) + 's';
                }
            });
            renderSignals();
            
            // Occasionally update metrics
            if (Math.random() < 0.1) {
                updateMetrics();
            }
        }
    }, 1000);
}

function updateMetrics() {
    const activeIncidents = document.querySelector('.metric-value');
    if (activeIncidents) {
        const current = parseInt(activeIncidents.textContent);
        const change = Math.random() < 0.5 ? -1 : 1;
        const newValue = Math.max(8, Math.min(15, current + change));
        animateNumber(activeIncidents, current, newValue);
    }
}

function animateNumber(element, from, to) {
    const duration = 500;
    const start = Date.now();
    
    function update() {
        const elapsed = Date.now() - start;
        const progress = Math.min(elapsed / duration, 1);
        const current = Math.round(from + (to - from) * progress);
        element.textContent = current;
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    update();
}
