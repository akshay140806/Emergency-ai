import { useEffect, useState } from 'react'
import './ResultSheet.css'

const CFG = {
  Police:  { color: '#1A56DB', bg: '#EEF2FF', label: 'POLICE DEPARTMENT',
    icon: <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg> },
  Medical: { color: '#059669', bg: '#ECFDF5', label: 'MEDICAL SERVICES',
    icon: <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg> },
  Fire:    { color: '#EA580C', bg: '#FFF7ED', label: 'FIRE DEPARTMENT',
    icon: <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d="M8.5 14.5A2.5 2.5 0 0011 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 11-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 002.5 3z"/></svg> },
  General: { color: '#DC2626', bg: '#FEF2F2', label: 'GENERAL EMERGENCY',
    icon: <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg> },
}
const PC = { High: '#DC2626', Medium: '#D97706', Low: '#059669' }

export default function ResultSheet({ result, onClose }) {
  const [confDisplay, setConfDisplay] = useState(0)
  const cfg = CFG[result.emergency_type] || CFG.General
  const conf = Math.round((result.confidence || 0) * 100)
  const circumference = 2 * Math.PI * 28

  useEffect(() => {
    let frame, current = 0
    const step = () => {
      current += 2
      if (current >= conf) { setConfDisplay(conf); return }
      setConfDisplay(current)
      frame = requestAnimationFrame(step)
    }
    frame = requestAnimationFrame(step)
    return () => cancelAnimationFrame(frame)
  }, [conf])

  const dashOffset = circumference - (confDisplay / 100) * circumference

  return (
    <>
      <div className="sheet-overlay" onClick={onClose} />
      <div className="result-sheet">
        <div className="sheet-handle" />
        <div className="sheet-header" style={{ background: cfg.bg, borderColor: cfg.color + '30' }}>
          <div style={{ color: cfg.color }}>{cfg.icon}</div>
          <div>
            <div className="sheet-type-name" style={{ color: cfg.color }}>{cfg.label}</div>
            <div className="sheet-text">"{result.text?.slice(0, 65)}{result.text?.length > 65 ? '…' : ''}"</div>
          </div>
        </div>

        <div className="sheet-stats">
          <div className="stat-box">
            <span className="stat-label">PRIORITY</span>
            <span className="stat-value" style={{ color: PC[result.priority] || '#0F172A' }}>{result.priority}</span>
          </div>
          <div className="stat-divider" />
          <div className="stat-box">
            <span className="stat-label">CONFIDENCE</span>
            <div className="conf-ring">
              <svg width="64" height="64" viewBox="0 0 64 64">
                <circle cx="32" cy="32" r="28" fill="none" stroke={cfg.color + '20'} strokeWidth="6"/>
                <circle cx="32" cy="32" r="28" fill="none" stroke={cfg.color} strokeWidth="6"
                  strokeDasharray={circumference} strokeDashoffset={dashOffset} strokeLinecap="round"
                  style={{ transform:'rotate(-90deg)', transformOrigin:'32px 32px', transition:'stroke-dashoffset 0.05s linear' }}/>
              </svg>
              <span className="conf-pct">{confDisplay}%</span>
            </div>
          </div>
          <div className="stat-divider" />
          <div className="stat-box">
            <span className="stat-label">TIME</span>
            <span className="stat-value" style={{ fontSize: 14 }}>{new Date(result.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
          </div>
        </div>

        <div className="sheet-row">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke={cfg.color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/>
          </svg>
          <span>{result.location || '13.0827°N, 80.2707°E — Chennai'}</span>
        </div>

        <div className="sheet-row status-row">
          <div className="status-dot" style={{ background: cfg.color }} />
          <span>Dispatching nearest {result.emergency_type} service...</span>
        </div>

        <button className="dispatch-btn" style={{ background: `linear-gradient(135deg, ${cfg.color}, ${cfg.color}cc)` }} onClick={onClose}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
          </svg>
          DISPATCH HELP NOW
        </button>
      </div>
    </>
  )
}
