import { useState, useEffect, useRef } from 'react'
import VoiceCall from './VoiceCall'
import './HomeTab.css'

const QUICK = [
  { type: 'police',  label: 'Police',  color: '#1A56DB', bg: '#EEF2FF',
    icon: <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg> },
  { type: 'medical', label: 'Medical', color: '#059669', bg: '#ECFDF5',
    icon: <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg> },
  { type: 'fire',    label: 'Fire',    color: '#EA580C', bg: '#FFF7ED',
    icon: <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M8.5 14.5A2.5 2.5 0 0011 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 11-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 002.5 3z"/></svg> },
  { type: 'general', label: 'General', color: '#DC2626', bg: '#FEF2F2',
    icon: <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg> },
]

const DEPT_CFG = {
  Police:  { color: '#1A56DB', bg: '#EEF2FF', label: 'POLICE DEPARTMENT' },
  Medical: { color: '#059669', bg: '#ECFDF5', label: 'MEDICAL SERVICES' },
  Fire:    { color: '#EA580C', bg: '#FFF7ED', label: 'FIRE DEPARTMENT' },
  General: { color: '#DC2626', bg: '#FEF2F2', label: 'GENERAL EMERGENCY' },
}

// ── REAL ML CLASSIFICATION (No local keywords!) ──────────────────────────
const getAPI = () => 'http://localhost:8001'

async function liveClassify(text) {
  if (!text.trim()) return null
  
  try {
    // Call REAL ML backend through proxy
    const res = await fetch(`${getAPI()}/api/emergency/report`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ 
        message: text,
        location: 'Live Preview',
        user_id: 'live_preview'
      })
    })
    
    if (!res.ok) return null
    
    const data = await res.json()
    const incident = data.incident || {}
    
    // Map ML types to UI types
    const typeMap = {
      'FIRE': 'Fire',
      'MEDICAL': 'Medical',
      'POLICE': 'Police',
      'DISTRESS': 'General'
    }
    
    return {
      type: typeMap[incident.incident_type] || 'General',
      conf: Math.round((incident.confidence || 0) * 100)
    }
  } catch (err) {
    console.error('Live ML classification error:', err)
    return null
  }
}

export default function HomeTab({ settings, analyze, loading, inputText, setInputText, showToast, setIncomingCall }) {
  const [holding, setHolding]       = useState(false)
  const [holdPct, setHoldPct]       = useState(0)
  const [isListening, setIsListening] = useState(false)
  const [isRecording, setIsRecording] = useState(false)
  const [liveResult, setLiveResult] = useState(null)
  const [classifying, setClassifying] = useState(false)
  const [voiceCallActive, setVoiceCallActive] = useState(false)
  const [capturedImage, setCapturedImage] = useState(null)
  const [analyzingImage, setAnalyzingImage] = useState(false)
  const holdRef      = useRef(null)
  const holdStart    = useRef(null)
  const recognRef    = useRef(null)
  const mediaRef     = useRef(null)
  const chunksRef    = useRef([])
  const debounceRef  = useRef(null)
  const fileInputRef = useRef(null)

  const circumference = 2 * Math.PI * 52

  const handleText = (val) => {
    setInputText(val)
    
    // Debounce ML classification (wait 800ms after user stops typing)
    if (debounceRef.current) clearTimeout(debounceRef.current)
    
    if (val.trim().length > 5) {
      setClassifying(true)
      debounceRef.current = setTimeout(async () => {
        const result = await liveClassify(val)
        setLiveResult(result)
        setClassifying(false)
      }, 800)
    } else {
      setLiveResult(null)
      setClassifying(false)
    }
  }

  // ── SOS hold ──────────────────────────────────────────────────────────────
  const startHold = (e) => {
    e.preventDefault()
    setHolding(true)
    holdStart.current = Date.now()
    holdRef.current = setInterval(() => {
      const pct = Math.min(((Date.now() - holdStart.current) / 3000) * 100, 100)
      setHoldPct(pct)
      if (pct >= 100) {
        clearInterval(holdRef.current)
        setHolding(false); setHoldPct(0)
        if (navigator.vibrate) navigator.vibrate([300, 100, 300])
        const msg = 'SOS ALERT — EMERGENCY! Need immediate help!'
        setInputText(msg)
        // Use ML classification for SOS
        liveClassify(msg).then(result => setLiveResult(result))
        analyze(msg)
      }
    }, 50)
  }
  const cancelHold = () => { clearInterval(holdRef.current); setHolding(false); setHoldPct(0) }

  // ── Voice (Speech Recognition) ────────────────────────────────────────────
  const toggleVoice = () => {
    if (isListening) {
      recognRef.current?.stop()
      setIsListening(false)
      return
    }
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SR) {
      showToast('Speech recognition not supported — use Chrome', 'warn')
      return
    }
    try {
      const r = new SR()
      r.lang = settings?.language === 'tamil' ? 'ta-IN' : 'en-IN'
      r.continuous = true
      r.interimResults = true
      r.onstart  = () => { setIsListening(true); showToast('🎤 Listening...', 'info') }
      r.onresult = async (e) => {
        const t = Array.from(e.results).map(x => x[0].transcript).join('')
        setInputText(t)
        // Use ML classification for voice input
        if (t.trim().length > 5) {
          const result = await liveClassify(t)
          setLiveResult(result)
        }
      }
      r.onend    = () => setIsListening(false)
      r.onerror  = (e) => {
        showToast('Mic error: ' + e.error, 'error')
        setIsListening(false)
      }
      recognRef.current = r
      r.start()
    } catch (err) {
      showToast('Could not start voice: ' + err.message, 'error')
    }
  }

  // ── Audio Record → backend ─────────────────────────────────────────────────
  const toggleRecord = async () => {
    if (isRecording) {
      mediaRef.current?.stop()
      setIsRecording(false)
      return
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const mr = new MediaRecorder(stream)
      chunksRef.current = []
      mr.ondataavailable = e => chunksRef.current.push(e.data)
      mr.onstop = async () => {
        stream.getTracks().forEach(t => t.stop())
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
        const fd = new FormData()
        fd.append('audio', blob, 'rec.webm')
        try {
          const api = window.location.port === '5173' ? 'http://localhost:8000' : ''
          const res = await fetch(`${api}/analyze-audio`, { method: 'POST', body: fd })
          const data = await res.json()
          setLiveResult({ type: data.emergency_type, conf: Math.round(data.confidence * 100) })
          showToast(`Detected: ${data.emergency_type} (${Math.round(data.confidence * 100)}%)`, 'success')
        } catch { showToast('Audio analysis failed', 'error') }
      }
      mr.start()
      mediaRef.current = mr
      setIsRecording(true)
      showToast('🔴 Recording...', 'info')
    } catch { showToast('Microphone access denied', 'error') }
  }

  // ── Image Capture & Analysis ───────────────────────────────────────────────
  const handleImageCapture = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return

    try {
      setAnalyzingImage(true)
      showToast('📸 Analyzing image with AI...', 'info')

      // Convert to base64
      const reader = new FileReader()
      reader.onload = async (event) => {
        const base64Image = event.target.result
        setCapturedImage(base64Image)

        try {
          // Send to ML backend for vision analysis
          const res = await fetch(`${getAPI()}/api/emergency/report`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              type: 'image',
              image_base64: base64Image,
              location: 'Image Upload',
              user_id: settings?.phone || 'anonymous'
            })
          })

          if (!res.ok) throw new Error('Image analysis failed')

          const data = await res.json()
          const incident = data.incident || {}
          const vision = incident.vision_analysis || {}

          // Map ML types to UI types
          const typeMap = {
            'FIRE': 'Fire',
            'MEDICAL': 'Medical',
            'POLICE': 'Police',
            'ACCIDENT': 'General',
            'FLOOD': 'General',
            'NONE': 'General'
          }

          const detectedType = typeMap[incident.incident_type] || 'General'
          
          setLiveResult({
            type: detectedType,
            conf: Math.round((incident.confidence || 0) * 100)
          })

          // Build description from vision analysis
          let description = incident.description || 'Emergency detected from image'
          if (vision.objects_detected && vision.objects_detected.length > 0) {
            description += `\n\nDetected: ${vision.objects_detected.join(', ')}`
          }
          if (vision.immediate_dangers && vision.immediate_dangers.length > 0) {
            description += `\n\nDangers: ${vision.immediate_dangers.join(', ')}`
          }

          setInputText(description)
          
          showToast(`✅ ${incident.incident_type} detected (${Math.round((incident.confidence || 0) * 100)}% confidence)`, 'success')
          
          // Auto-analyze if high confidence
          if (incident.confidence > 0.7 && vision.requires_immediate_response) {
            setTimeout(() => analyze(description), 1000)
          }
        } catch (err) {
          console.error('Image analysis error:', err)
          showToast('Image analysis failed. Please try again.', 'error')
        } finally {
          setAnalyzingImage(false)
        }
      }
      reader.readAsDataURL(file)
    } catch (err) {
      console.error('Image capture error:', err)
      showToast('Failed to process image', 'error')
      setAnalyzingImage(false)
    }
  }

  const triggerImageCapture = () => {
    fileInputRef.current?.click()
  }

  const removeImage = () => {
    setCapturedImage(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  const dashOffset = circumference - (holdPct / 100) * circumference

  return (
    <div className="home-tab">
      {/* Header */}
      <div className="home-header">
        <div className="home-brand">
          <div className="brand-icon">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
              <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
            </svg>
          </div>
          <span className="brand-name">GUARDIAN</span>
        </div>
        <span className="header-badge">● LIVE</span>
      </div>

      <div className="home-scroll">
        {/* Greeting */}
        <div className="greeting-card">
          <div>
            <p className="greeting-eyebrow">EMERGENCY RESPONSE SYSTEM</p>
            <h1 className="greeting-name">{settings?.name ? `Hello, ${settings.name}` : 'Stay Protected'}</h1>
          </div>
          <div className="greeting-shield">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
            </svg>
          </div>
        </div>

        {/* SOS */}
        <div className="sos-section">
          <div className={`sos-rings ${holding ? 'active' : ''}`}>
            <div className="sos-ring r1"/><div className="sos-ring r2"/><div className="sos-ring r3"/>
          </div>
          <button
            className={`sos-btn ${holding ? 'holding' : ''}`}
            onMouseDown={startHold} onTouchStart={startHold}
            onMouseUp={cancelHold}  onMouseLeave={cancelHold} onTouchEnd={cancelHold}
          >
            <svg className="sos-progress" viewBox="0 0 120 120">
              <circle cx="60" cy="60" r="52" fill="none" stroke="rgba(255,255,255,0.2)" strokeWidth="4"/>
              <circle cx="60" cy="60" r="52" fill="none" stroke="white" strokeWidth="4"
                strokeDasharray={circumference} strokeDashoffset={dashOffset} strokeLinecap="round"
                style={{ transform:'rotate(-90deg)', transformOrigin:'60px 60px', transition:'stroke-dashoffset 0.05s linear' }}/>
            </svg>
            <div className="sos-inner">
              <svg width="28" height="28" viewBox="0 0 24 24" fill="white">
                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
              </svg>
              <span className="sos-label">SOS</span>
              <span className="sos-sub">{holding ? `${Math.round(holdPct)}%` : 'HOLD 3s'}</span>
            </div>
          </button>
        </div>

        {/* Quick Actions */}
        <div className="quick-grid">
          {QUICK.map(q => (
            <button key={q.type} className="quick-card"
              style={{ borderLeft: `3px solid ${q.color}` }}
              onClick={async () => {
                const m = `${q.label} emergency! Need immediate assistance!`
                setInputText(m)
                // Use ML classification for quick actions
                const result = await liveClassify(m)
                setLiveResult(result)
                analyze(m)
              }}
              disabled={loading}
            >
              <div className="quick-icon" style={{ color: q.color, background: q.bg }}>{q.icon}</div>
              <span className="quick-label">{q.label}</span>
            </button>
          ))}
        </div>

        {/* Live Prediction Banner */}
        {classifying && (
          <div className="live-prediction" style={{ background: '#F3F4F6', borderColor: '#D1D5DB' }}>
            <div className="live-dot" style={{ background: '#6B7280', animation: 'pulse 1.5s infinite' }}/>
            <div className="live-info">
              <span className="live-dept" style={{ color: '#6B7280' }}>ANALYZING WITH ML...</span>
              <span className="live-conf">Processing...</span>
            </div>
          </div>
        )}
        {!classifying && liveResult && (() => {
          const cfg = DEPT_CFG[liveResult.type] || DEPT_CFG.General
          return (
            <div className="live-prediction" style={{ background: cfg.bg, borderColor: cfg.color + '40' }}>
              <div className="live-dot" style={{ background: cfg.color }}/>
              <div className="live-info">
                <span className="live-dept" style={{ color: cfg.color }}>{cfg.label}</span>
                <span className="live-conf">ML Confidence: {liveResult.conf}%</span>
              </div>
              <div className="live-conf-bar">
                <div className="live-conf-fill" style={{ width: `${liveResult.conf}%`, background: cfg.color }}/>
              </div>
            </div>
          )
        })()}

        {/* Input */}
        <div className="input-section">
          <div className="input-label-row">
            <span className="input-label">DESCRIBE EMERGENCY</span>
            <div className="input-controls">
              {/* Speech Recognition */}
              <button
                className={`ctrl-btn ${isListening ? 'active-blue' : ''}`}
                onClick={toggleVoice}
                title="Voice to Text (Chrome)"
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M12 1a3 3 0 00-3 3v8a3 3 0 006 0V4a3 3 0 00-3-3z"/>
                  <path d="M19 10v2a7 7 0 01-14 0v-2"/>
                  <line x1="12" y1="19" x2="12" y2="23"/>
                  <line x1="8" y1="23" x2="16" y2="23"/>
                </svg>
                {isListening
                  ? <span className="ctrl-label">Stop</span>
                  : <span className="ctrl-label">Voice</span>}
              </button>
              {/* Audio Record */}
              <button
                className={`ctrl-btn ${isRecording ? 'active-red' : ''}`}
                onClick={toggleRecord}
                title="Record Audio"
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill={isRecording ? '#DC2626' : 'none'} stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <circle cx="12" cy="12" r="10"/>
                  {isRecording
                    ? <rect x="9" y="9" width="6" height="6" fill="#DC2626" stroke="none"/>
                    : <circle cx="12" cy="12" r="3"/>}
                </svg>
                {isRecording
                  ? <span className="ctrl-label">Stop</span>
                  : <span className="ctrl-label">Record</span>}
              </button>
              {/* Image Capture */}
              <button
                className={`ctrl-btn ${analyzingImage ? 'active-green' : ''}`}
                onClick={triggerImageCapture}
                disabled={analyzingImage}
                title="Capture/Upload Image"
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M23 19a2 2 0 01-2 2H3a2 2 0 01-2-2V8a2 2 0 012-2h4l2-3h6l2 3h4a2 2 0 012 2z"/>
                  <circle cx="12" cy="13" r="4"/>
                </svg>
                {analyzingImage
                  ? <span className="ctrl-label">...</span>
                  : <span className="ctrl-label">Photo</span>}
              </button>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                capture="environment"
                onChange={handleImageCapture}
                style={{ display: 'none' }}
              />
            </div>
          </div>

          {/* Wave animation */}
          {(isListening || isRecording) && (
            <div className="wave-bars">
              {[...Array(14)].map((_, i) => (
                <div key={i} className="wave-bar"
                  style={{ animationDelay: `${i * 0.07}s`, background: isRecording ? '#DC2626' : '#1A56DB' }}/>
              ))}
              <span className="wave-label">{isListening ? 'Listening...' : 'Recording...'}</span>
            </div>
          )}

          {/* Image Preview */}
          {capturedImage && (
            <div className="image-preview-container">
              <div className="image-preview">
                <img src={capturedImage} alt="Captured emergency" />
                <button className="remove-image-btn" onClick={removeImage} title="Remove image">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round">
                    <line x1="18" y1="6" x2="6" y2="18"/>
                    <line x1="6" y1="6" x2="18" y2="18"/>
                  </svg>
                </button>
              </div>
              <span className="image-preview-label">📸 Image captured - AI analysis complete</span>
            </div>
          )}

          <div className="input-box">
            <textarea
              value={inputText}
              onChange={e => handleText(e.target.value)}
              placeholder="Type, speak, or record your emergency in English or Tamil..."
              rows={3}
            />
            <div className="input-actions">
              {inputText && (
                <button className="clear-x-btn" onClick={() => { setInputText(''); setLiveResult(null) }}>
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round">
                    <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
                  </svg>
                </button>
              )}
            </div>
          </div>

          <button className="analyze-btn" onClick={() => analyze(inputText)} disabled={loading || !inputText.trim()}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
            </svg>
            ANALYZE &amp; DISPATCH
          </button>
        </div>

        {/* Voice AI Call Button */}
        <button className="voice-call-btn" onClick={() => setVoiceCallActive(true)}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81 19.79 19.79 0 01.4 1.14 2 2 0 012.18 1h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.91 8.15a16 16 0 006.94 6.94l1.51-1.51a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/>
          </svg>
          <div className="voice-call-btn-content">
            <span className="voice-call-btn-title">EMERGENCY CALL</span>
            <span className="voice-call-btn-subtitle">Speak with AI Assistant</span>
          </div>
        </button>

        {/* Simulate Call */}
        <button className="sim-btn" onClick={() => {
          const msgs = [
            'மூச்சு விட முடியவில்லை உதவி வேண்டும்',
            'Someone is following me near T Nagar, need police',
            'Fire in Anna Nagar building, 5 people trapped',
            'Heart attack near Velachery, need ambulance',
          ]
          setIncomingCall({ message: msgs[Math.floor(Math.random() * msgs.length)] })
        }}>
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81 19.79 19.79 0 01.4 1.14 2 2 0 012.18 1h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.91 8.15a16 16 0 006.94 6.94l1.51-1.51a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/>
          </svg>
          SIMULATE INCOMING CALL
        </button>
      </div>

      {/* Voice Call Modal */}
      {voiceCallActive && (
        <VoiceCall
          onClose={() => setVoiceCallActive(false)}
          showToast={showToast}
          settings={settings}
        />
      )}
    </div>
  )
}
