import { useState, useEffect } from 'react'
import PhoneFrame    from './components/PhoneFrame'
import HomeTab       from './components/HomeTab'
import HistoryTab    from './components/HistoryTab'
import ContactsTab   from './components/ContactsTab'
import SettingsTab   from './components/SettingsTab'
import BottomNav     from './components/BottomNav'
import ResultSheet   from './components/ResultSheet'
import IncomingCall  from './components/IncomingCall'
import Toast         from './components/Toast'
import './App.css'

const getAPI = () => 'http://localhost:8001'  // Always use proxy API

const severityToPriority = (score = 0) => {
  if (score > 70) return 'high'
  if (score > 40) return 'medium'
  return 'low'
}

const toHistoryEntry = (incident) => ({
  emergency_type: incident.incident_type || 'UNKNOWN',
  priority: severityToPriority(incident.severity_score || 0),
  confidence: incident.confidence || 0,
  severity: incident.severity_score || 0,
  incident_id: incident.incident_id,
  location: incident.location || 'Unknown',
  text: incident.description || 'Emergency reported',
  time: incident.timestamp || new Date().toISOString(),
  id: incident.incident_id || Date.now(),
  source: incident.reporter_id || 'unknown'
})

const DEFAULT = {
  name: '', phone: '', language: 'both',
  sound: true, vibration: true, location: true,
  bloodGroup: '', medical: ''
}

export default function App() {
  const [tab, setTab]         = useState('home')
  const [settings, setSettings] = useState(() => {
    try { return { ...DEFAULT, ...JSON.parse(localStorage.getItem('guardian_settings') || '{}') } }
    catch { return DEFAULT }
  })
  const [history, setHistory] = useState(() => {
    try { return JSON.parse(localStorage.getItem('guardian_history') || '[]') }
    catch { return [] }
  })
  const [result, setResult]       = useState(null)
  const [sheetOpen, setSheetOpen] = useState(false)
  const [incomingCall, setIncomingCall] = useState(null)
  const [loading, setLoading]     = useState(false)
  const [toast, setToast]         = useState(null)
  const [inputText, setInputText] = useState('')

  useEffect(() => { localStorage.setItem('guardian_settings', JSON.stringify(settings)) }, [settings])
  useEffect(() => { localStorage.setItem('guardian_history',  JSON.stringify(history))  }, [history])

  useEffect(() => {
    let cancelled = false

    const syncHistoryFromGateway = async () => {
      try {
        const res = await fetch(`${getAPI()}/api/incidents/all?limit=100`)
        if (!res.ok) return
        const data = await res.json()
        const remoteIncidents = (data.incidents || []).map(toHistoryEntry)

        if (cancelled || remoteIncidents.length === 0) return

        setHistory((current) => {
          const byIncidentId = new Map()

          current.forEach((item) => {
            const key = item.incident_id || item.id
            if (key) byIncidentId.set(key, item)
          })

          remoteIncidents.forEach((item) => {
            const key = item.incident_id || item.id
            if (key && !byIncidentId.has(key)) {
              byIncidentId.set(key, item)
            }
          })

          return Array.from(byIncidentId.values())
            .sort((a, b) => new Date(b.time).getTime() - new Date(a.time).getTime())
            .slice(0, 100)
        })
      } catch {
        // Keep local history if sync fails.
      }
    }

    syncHistoryFromGateway()
    const timer = setInterval(syncHistoryFromGateway, 5000)

    return () => {
      cancelled = true
      clearInterval(timer)
    }
  }, [])

  const showToast = (msg, type = 'info') => {
    setToast({ msg, type })
    setTimeout(() => setToast(null), 3500)
  }

  // SMS alerts handled by backend automatically

  // ── Get User Location ─────────────────────────────────────────────────────
  const getUserLocation = () => {
    return new Promise((resolve) => {
      if (!navigator.geolocation) {
        resolve('Location unavailable')
        return
      }
      
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude } = position.coords
          resolve(`${latitude.toFixed(6)}, ${longitude.toFixed(6)}`)
        },
        (error) => {
          console.warn('Geolocation error:', error)
          resolve('Location unavailable')
        },
        { timeout: 5000, enableHighAccuracy: true }
      )
    })
  }

  // ── Analyze with REAL ML Backend ──────────────────────────────────────────
  const analyze = async (text) => {
    if (!text?.trim()) { showToast('Enter an emergency message', 'warn'); return }
    setLoading(true)
    try {
      // Get user's actual location
      const userLocation = await getUserLocation()
      
      // Prepare comprehensive user data
      const userData = {
        message: text,
        location: userLocation,
        user_id: settings.phone || 'mobile_user',
        user_name: settings.name || 'Anonymous',
        user_phone: settings.phone || 'Not provided',
        language: settings.language || 'english',
        timestamp: new Date().toISOString()
      }
      
      // Call real backend through proxy
      const res = await fetch(`${getAPI()}/api/emergency/report`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(userData)
      })
      if (!res.ok) throw new Error('Server error')
      const data = await res.json()
      
      // Extract incident details from real response
      const incident = data.incident || {}
      const entry = {
        ...toHistoryEntry(incident),
        text,
        time: new Date().toISOString(),
        id: incident.incident_id || Date.now()
      }
      
      setResult(entry)
      setSheetOpen(true)
      setHistory(h => [entry, ...h].slice(0, 100))
      
      showToast('Emergency reported successfully!', 'success')
    } catch (err) {
      console.error('Error:', err)
      showToast('Backend offline — ensure all services running', 'error')
    } finally {
      setLoading(false)
    }
  }

  const TABS = { home: HomeTab, history: HistoryTab, contacts: ContactsTab, settings: SettingsTab }
  const ActiveTab = TABS[tab]

  return (
    <PhoneFrame>
      <div className="app">
        <ActiveTab
          settings={settings}   setSettings={setSettings}
          history={history}     setHistory={setHistory}
          analyze={analyze}     loading={loading}
          inputText={inputText} setInputText={setInputText}
          showToast={showToast}
          setIncomingCall={setIncomingCall}
        />
        <BottomNav tab={tab} setTab={setTab} />

        {sheetOpen && result && (
          <ResultSheet result={result} onClose={() => setSheetOpen(false)} />
        )}
        {incomingCall && (
          <IncomingCall
            call={incomingCall}
            onAccept={(msg) => { setIncomingCall(null); setInputText(msg); analyze(msg) }}
            onDecline={() => { setIncomingCall(null); showToast('Call declined') }}
          />
        )}
        {toast && <Toast msg={toast.msg} type={toast.type} />}
        {loading && (
          <div className="loading-overlay">
            <div className="spinner"/>
            <p>Analyzing...</p>
          </div>
        )}
      </div>
    </PhoneFrame>
  )
}
