// ═══════════════════════════════════════
// CONFIGURATION & STATE
// ═══════════════════════════════════════
const API_URL = 'http://localhost:8000';

let appState = {
    currentTab: 'homeTab',
    isRecording: false,
    sosHoldTimer: null,
    sosHoldDuration: 0,
    recognition: null,
    settings: {
        name: 'User',
        phone: '',
        language: 'both',
        soundAlerts: true,
        vibration: true,
        autoLocation: true,
        bloodGroup: '',
        medicalConditions: ''
    },
    history: [],
    contacts: []
};

// ═══════════════════════════════════════
// INITIALIZATION
// ═══════════════════════════════════════
document.addEventListener('DOMContentLoaded', () => {
    loadSettings();
    loadHistory();
    loadContacts();
    initializeApp();
    setupEventListeners();
    updateClock();
    setInterval(updateClock, 1000);
    checkBackendConnection();
});

function initializeApp() {
    updateGreeting();
    updateProfileAvatar();
    applySettings();
}

function loadSettings() {
    const saved = localStorage.getItem('emergencySettings');
    if (saved) {
        appState.settings = { ...appState.settings, ...JSON.parse(saved) };
    }
}

function saveSettings() {
    localStorage.setItem('emergencySettings', JSON.stringify(appState.settings));
}

function loadHistory() {
    const saved = localStorage.getItem('emergencyHistory');
    if (saved) {
        appState.history = JSON.parse(saved);
        renderHistory();
    }
}

function saveHistory() {
    localStorage.setItem('emergencyHistory', JSON.stringify(appState.history));
}


function loadContacts() {
    const saved = localStorage.getItem('personalContacts');
    if (saved) {
        appState.contacts = JSON.parse(saved);
        renderContacts();
    }
}

function saveContacts() {
    localStorage.setItem('personalContacts', JSON.stringify(appState.contacts));
}

async function checkBackendConnection() {
    try {
        const response = await fetch(`${API_URL}/`);
        if (response.ok) {
            showToast('✓ System ready');
        }
    } catch (error) {
        showToast('⚠️ Backend offline');
    }
}

// ═══════════════════════════════════════
// EVENT LISTENERS
// ═══════════════════════════════════════
function setupEventListeners() {
    // Bottom Navigation
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => switchTab(item.dataset.tab));
    });

    // Header Settings Button
    document.getElementById('headerSettingsBtn').addEventListener('click', () => {
        switchTab('settingsTab');
    });

    // SOS Button
    const sosButton = document.getElementById('sosButton');
    sosButton.addEventListener('mousedown', startSOSHold);
    sosButton.addEventListener('touchstart', startSOSHold);
    sosButton.addEventListener('mouseup', cancelSOSHold);
    sosButton.addEventListener('touchend', cancelSOSHold);
    sosButton.addEventListener('mouseleave', cancelSOSHold);

    // Quick Action Cards
    document.querySelectorAll('.quick-card').forEach(card => {
        card.addEventListener('click', (e) => handleQuickAction(e, card.dataset.type));
    });

    // Emergency Input
    const emergencyInput = document.getElementById('emergencyInput');
    emergencyInput.addEventListener('input', () => {
        const clearBtn = document.getElementById('clearInputBtn');
        clearBtn.classList.toggle('hidden', !emergencyInput.value);
    });

    document.getElementById('clearInputBtn').addEventListener('click', () => {
        emergencyInput.value = '';
        document.getElementById('clearInputBtn').classList.add('hidden');
    });

    // Mic Button
    document.getElementById('micButton').addEventListener('click', toggleVoiceInput);

    // Analyze Button
    document.getElementById('analyzeButton').addEventListener('click', analyzeEmergency);

    // Bottom Sheet
    document.getElementById('bottomSheetOverlay').addEventListener('click', closeBottomSheet);
    document.getElementById('dispatchButton').addEventListener('click', dispatchHelp);

    // Incoming Call
    document.getElementById('floatingCallBtn').addEventListener('click', simulateIncomingCall);
    document.getElementById('acceptCallBtn').addEventListener('click', acceptCall);
    document.getElementById('declineCallBtn').addEventListener('click', declineCall);

    // History
    document.getElementById('clearHistoryBtn').addEventListener('click', clearHistory);

    // Contacts
    document.getElementById('addContactBtn').addEventListener('click', addContact);

    // Settings
    document.querySelectorAll('.pill').forEach(pill => {
        pill.addEventListener('click', () => selectLanguage(pill.dataset.lang));
    });
    document.getElementById('saveSettingsBtn').addEventListener('click', saveSettingsHandler);
}


// ═══════════════════════════════════════
// TAB NAVIGATION
// ═══════════════════════════════════════
function switchTab(tabId) {
    // Hide all tabs
    document.querySelectorAll('.tab-pane').forEach(pane => {
        pane.classList.remove('active');
    });

    // Show selected tab
    document.getElementById(tabId).classList.add('active');

    // Update nav items
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
        if (item.dataset.tab === tabId) {
            item.classList.add('active');
        }
    });

    // Move indicator
    const navItems = Array.from(document.querySelectorAll('.nav-item'));
    const activeIndex = navItems.findIndex(item => item.dataset.tab === tabId);
    const indicator = document.querySelector('.nav-indicator');
    indicator.style.left = `${activeIndex * 25}%`;

    appState.currentTab = tabId;
}

// ═══════════════════════════════════════
// SOS BUTTON
// ═══════════════════════════════════════
function startSOSHold(e) {
    e.preventDefault();
    const sosButton = document.getElementById('sosButton');
    const countdownRing = sosButton.querySelector('.countdown-ring');
    
    countdownRing.classList.add('active');
    appState.sosHoldDuration = 0;

    appState.sosHoldTimer = setInterval(() => {
        appState.sosHoldDuration += 100;
        if (appState.sosHoldDuration >= 3000) {
            triggerSOS();
            cancelSOSHold();
        }
    }, 100);
}

function cancelSOSHold() {
    if (appState.sosHoldTimer) {
        clearInterval(appState.sosHoldTimer);
        appState.sosHoldTimer = null;
    }
    const sosButton = document.getElementById('sosButton');
    const countdownRing = sosButton.querySelector('.countdown-ring');
    countdownRing.classList.remove('active');
}

function triggerSOS() {
    if (appState.settings.soundAlerts) {
        playAlertSound();
    }
    if (appState.settings.vibration && navigator.vibrate) {
        navigator.vibrate([200, 100, 200]);
    }
    
    document.getElementById('emergencyInput').value = '🚨 SOS ALERT! EMERGENCY! Need immediate help!';
    analyzeEmergency();
    showToast('🚨 SOS Activated!');
}

function playAlertSound() {
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const oscillator = audioContext.createOscillator();
    const gainNode = audioContext.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(audioContext.destination);
    
    oscillator.frequency.value = 800;
    oscillator.type = 'sine';
    
    gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);
    
    oscillator.start(audioContext.currentTime);
    oscillator.stop(audioContext.currentTime + 0.5);
}


// ═══════════════════════════════════════
// QUICK ACTIONS
// ═══════════════════════════════════════
function handleQuickAction(e, type) {
    // Ripple effect
    const ripple = e.currentTarget.querySelector('.ripple');
    const rect = e.currentTarget.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    
    ripple.style.left = x + 'px';
    ripple.style.top = y + 'px';
    ripple.style.transform = 'scale(0)';
    ripple.style.opacity = '1';
    
    setTimeout(() => {
        ripple.style.transform = 'scale(4)';
        ripple.style.opacity = '0';
    }, 10);

    // Set emergency message
    const messages = {
        police: 'Emergency! Need police assistance immediately!',
        medical: 'Medical emergency! Need ambulance now!',
        fire: 'Fire emergency! Need fire service immediately!',
        general: 'Emergency! Need immediate help!'
    };

    document.getElementById('emergencyInput').value = messages[type];
    analyzeEmergency();
}

// ═══════════════════════════════════════
// VOICE INPUT
// ═══════════════════════════════════════
function toggleVoiceInput() {
    const micButton = document.getElementById('micButton');
    
    if (appState.isRecording) {
        stopVoiceInput();
    } else {
        startVoiceInput();
    }
}

function startVoiceInput() {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        showToast('⚠️ Speech recognition not supported');
        return;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    appState.recognition = new SpeechRecognition();
    
    const lang = appState.settings.language === 'tamil' ? 'ta-IN' : 
                 appState.settings.language === 'english' ? 'en-IN' : 'en-IN';
    
    appState.recognition.lang = lang;
    appState.recognition.continuous = false;
    appState.recognition.interimResults = true;

    appState.recognition.onstart = () => {
        appState.isRecording = true;
        document.getElementById('micButton').classList.add('recording');
        showToast('🎤 Listening...');
    };

    appState.recognition.onresult = (event) => {
        const transcript = Array.from(event.results)
            .map(result => result[0].transcript)
            .join('');
        document.getElementById('emergencyInput').value = transcript;
    };

    appState.recognition.onend = () => {
        stopVoiceInput();
    };

    appState.recognition.onerror = (event) => {
        showToast('⚠️ ' + event.error);
        stopVoiceInput();
    };

    appState.recognition.start();
}

function stopVoiceInput() {
    if (appState.recognition) {
        appState.recognition.stop();
    }
    appState.isRecording = false;
    document.getElementById('micButton').classList.remove('recording');
}


// ═══════════════════════════════════════
// EMERGENCY ANALYSIS
// ═══════════════════════════════════════
async function analyzeEmergency() {
    const text = document.getElementById('emergencyInput').value.trim();
    
    if (!text) {
        showToast('⚠️ Please describe the emergency');
        return;
    }

    showLoading();

    try {
        const response = await fetch(`${API_URL}/analyze-text`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });

        if (!response.ok) throw new Error('Analysis failed');

        const data = await response.json();
        hideLoading();
        showResult(text, data);
        addToHistory(text, data);
    } catch (error) {
        hideLoading();
        showToast('❌ Error: ' + error.message);
    }
}

function showResult(text, data) {
    const icons = {
        'Police': '🚓',
        'Medical': '🚑',
        'Fire': '🔥',
        'General': '⚠️'
    };

    document.getElementById('resultIcon').textContent = icons[data.emergency_type] || '⚠️';
    document.getElementById('resultType').textContent = data.emergency_type + ' Emergency';
    
    const priorityPill = document.getElementById('priorityPill');
    priorityPill.textContent = data.priority;
    priorityPill.className = `priority-pill ${data.priority.toLowerCase()}`;

    // Animate confidence meter
    const confidence = Math.round(data.confidence * 100);
    animateConfidence(confidence);

    document.getElementById('locationText').textContent = data.location || 'Detecting location...';
    document.getElementById('statusText').textContent = `Dispatching nearest ${data.emergency_type} service...`;

    openBottomSheet();
}

function animateConfidence(targetValue) {
    const progressCircle = document.getElementById('progressCircle');
    const progressText = document.getElementById('confidenceText');
    const circumference = 2 * Math.PI * 40;
    
    let current = 0;
    const duration = 1000;
    const increment = targetValue / (duration / 16);

    const animate = () => {
        current += increment;
        if (current >= targetValue) {
            current = targetValue;
        }

        const offset = circumference - (current / 100) * circumference;
        progressCircle.style.strokeDashoffset = offset;
        progressText.textContent = Math.round(current) + '%';

        if (current < targetValue) {
            requestAnimationFrame(animate);
        }
    };

    animate();
}

function openBottomSheet() {
    document.getElementById('bottomSheetOverlay').classList.add('active');
    document.getElementById('bottomSheet').classList.add('active');
}

function closeBottomSheet() {
    document.getElementById('bottomSheetOverlay').classList.remove('active');
    document.getElementById('bottomSheet').classList.remove('active');
}

function dispatchHelp() {
    showToast('✓ Help dispatched!');
    closeBottomSheet();
}


// ═══════════════════════════════════════
// HISTORY
// ═══════════════════════════════════════
function addToHistory(text, data) {
    const historyItem = {
        id: Date.now(),
        text,
        type: data.emergency_type,
        priority: data.priority,
        timestamp: new Date().toLocaleString(),
        location: data.location || 'Detecting...',
        confidence: data.confidence || 0
    };

    appState.history.unshift(historyItem);
    if (appState.history.length > 50) {
        appState.history = appState.history.slice(0, 50);
    }

    saveHistory();
    renderHistory();
}

function renderHistory() {
    const historyList = document.getElementById('historyList');
    const emptyState = document.getElementById('emptyHistory');

    if (appState.history.length === 0) {
        historyList.innerHTML = '';
        emptyState.style.display = 'block';
        return;
    }

    emptyState.style.display = 'none';

    const icons = {
        'Police': '🚓',
        'Medical': '🚑',
        'Fire': '🔥',
        'General': '⚠️'
    };

    historyList.innerHTML = appState.history.map(item => `
        <div class="history-item ${item.type.toLowerCase()}">
            <div class="history-icon">${icons[item.type]}</div>
            <div class="history-details">
                <div class="history-type">${item.type} Emergency</div>
                <div class="history-location" style="font-size:0.85rem;color:#666;margin-top:2px">📍 ${item.location || 'Unknown location'}</div>
                <div class="history-time">${item.timestamp}</div>
            </div>
            <span class="priority-pill ${item.priority.toLowerCase()}">${item.priority}</span>
        </div>
    `).join('');
}

function clearHistory() {
    if (confirm('Clear all emergency history?')) {
        appState.history = [];
        saveHistory();
        renderHistory();
        showToast('✓ History cleared');
    }
}

// ═══════════════════════════════════════
// CONTACTS
// ═══════════════════════════════════════
function addContact() {
    const name = document.getElementById('contactName').value.trim();
    const phone = document.getElementById('contactPhone').value.trim();

    if (!name || !phone) {
        showToast('⚠️ Please fill all fields');
        return;
    }

    const contact = {
        id: Date.now(),
        name,
        phone,
        initials: name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
    };

    appState.contacts.push(contact);
    saveContacts();
    renderContacts();

    document.getElementById('contactName').value = '';
    document.getElementById('contactPhone').value = '';
    showToast('✓ Contact added');
}

function renderContacts() {
    const list = document.getElementById('personalContactsList');
    
    list.innerHTML = appState.contacts.map(contact => `
        <div class="contact-card">
            <div class="contact-avatar">${contact.initials}</div>
            <div class="contact-info">
                <div class="contact-name">${contact.name}</div>
                <div class="contact-number">${contact.phone}</div>
            </div>
            <a href="tel:${contact.phone}" class="call-btn">📞</a>
        </div>
    `).join('');
}


// ═══════════════════════════════════════
// SETTINGS
// ═══════════════════════════════════════
function applySettings() {
    document.getElementById('settingsName').value = appState.settings.name;
    document.getElementById('settingsPhone').value = appState.settings.phone;
    document.getElementById('soundToggle').checked = appState.settings.soundAlerts;
    document.getElementById('vibrationToggle').checked = appState.settings.vibration;
    document.getElementById('locationToggle').checked = appState.settings.autoLocation;
    document.getElementById('bloodGroup').value = appState.settings.bloodGroup;
    document.getElementById('medicalConditions').value = appState.settings.medicalConditions;

    // Language pills
    document.querySelectorAll('.pill').forEach(pill => {
        pill.classList.toggle('active', pill.dataset.lang === appState.settings.language);
    });
}

function selectLanguage(lang) {
    appState.settings.language = lang;
    document.querySelectorAll('.pill').forEach(pill => {
        pill.classList.toggle('active', pill.dataset.lang === lang);
    });
}

function saveSettingsHandler() {
    appState.settings.name = document.getElementById('settingsName').value || 'User';
    appState.settings.phone = document.getElementById('settingsPhone').value;
    appState.settings.soundAlerts = document.getElementById('soundToggle').checked;
    appState.settings.vibration = document.getElementById('vibrationToggle').checked;
    appState.settings.autoLocation = document.getElementById('locationToggle').checked;
    appState.settings.bloodGroup = document.getElementById('bloodGroup').value;
    appState.settings.medicalConditions = document.getElementById('medicalConditions').value;

    saveSettings();
    updateGreeting();
    updateProfileAvatar();
    showToast('✓ Settings saved');
}

function updateGreeting() {
    document.getElementById('greetingName').textContent = `Hello, ${appState.settings.name} 👋`;
}

function updateProfileAvatar() {
    const initials = appState.settings.name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
    document.getElementById('profileAvatar').textContent = initials || 'U';
}

// ═══════════════════════════════════════
// INCOMING CALL
// ═══════════════════════════════════════
function simulateIncomingCall() {
    const messages = [
        'மூச்சு விட முடியவில்லை உதவி வேண்டும்',
        'Someone is attacking me, please send police',
        'Fire in my building, need help immediately',
        'Heart attack symptoms, need ambulance',
        'Accident on highway, multiple injuries'
    ];

    const randomMessage = messages[Math.floor(Math.random() * messages.length)];
    document.getElementById('callerMessage').textContent = randomMessage;
    document.getElementById('incomingCallOverlay').classList.remove('hidden');
}

function acceptCall() {
    const message = document.getElementById('callerMessage').textContent;
    document.getElementById('incomingCallOverlay').classList.add('hidden');
    document.getElementById('emergencyInput').value = message;
    switchTab('homeTab');
    setTimeout(() => analyzeEmergency(), 500);
}

function declineCall() {
    document.getElementById('incomingCallOverlay').classList.add('hidden');
    showToast('Call declined');
}


// ═══════════════════════════════════════
// UTILITY FUNCTIONS
// ═══════════════════════════════════════
function updateClock() {
    const now = new Date();
    const hours = now.getHours();
    const minutes = now.getMinutes().toString().padStart(2, '0');
    const ampm = hours >= 12 ? 'PM' : 'AM';
    const displayHours = hours % 12 || 12;

    document.getElementById('liveClock').textContent = `${displayHours}:${minutes} ${ampm}`;
    document.getElementById('statusTime').textContent = `${displayHours}:${minutes}`;
}

function showToast(message) {
    const toast = document.getElementById('toast');
    const toastMessage = document.getElementById('toastMessage');
    
    toastMessage.textContent = message;
    toast.classList.remove('hidden');

    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

function showLoading() {
    document.getElementById('loadingOverlay').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loadingOverlay').classList.add('hidden');
}

// ═══════════════════════════════════════
// INITIALIZATION COMPLETE
// ═══════════════════════════════════════
console.log('🚨 Smart Emergency AI initialized');
console.log('📱 Professional mobile interface loaded');
console.log('✅ All systems ready');
