import { useState } from 'react'
import VoiceCall from './VoiceCall'
import './ContactsTab.css'

const OFFICIAL = [
  { name: 'Police', number: '100', color: '#1A56DB', bg: '#EEF2FF',
    icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg> },
  { name: 'Ambulance', number: '108', color: '#059669', bg: '#ECFDF5',
    icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg> },
  { name: 'Fire Service', number: '101', color: '#EA580C', bg: '#FFF7ED',
    icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M8.5 14.5A2.5 2.5 0 0011 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 11-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 002.5 3z"/></svg> },
  { name: 'Disaster Mgmt', number: '1078', color: '#DC2626', bg: '#FEF2F2',
    icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg> },
  { name: 'Women Helpline', number: '1091', color: '#7C3AED', bg: '#F5F3FF',
    icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z"/></svg> },
  { name: 'Child Helpline', number: '1098', color: '#0EA5E9', bg: '#F0F9FF',
    icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87"/><path d="M16 3.13a4 4 0 010 7.75"/></svg> },
]

export default function ContactsTab({ settings, showToast }) {
  const [voiceCallActive, setVoiceCallActive] = useState(false)
  const [selectedService, setSelectedService] = useState(null)

  const handleCall = (service) => {
    // Set the selected service and open voice call
    setSelectedService(service)
    setVoiceCallActive(true)
  }

  return (
    <div className="contacts-tab">
      <div className="tab-topbar">
        <p className="tab-eyebrow">EMERGENCY NETWORK</p>
        <h2 className="tab-title">Alert Numbers</h2>
      </div>

      <div className="contacts-scroll">
        <div className="contacts-info">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#1A56DB" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
          </svg>
          <p>Tap any number to start AI-powered emergency call. Speak your emergency and AI will assist you.</p>
        </div>

        <p className="section-label">OFFICIAL EMERGENCY SERVICES</p>
        {OFFICIAL.map(o => (
          <div key={o.name} className="contact-row">
            <div className="contact-avatar" style={{ background: o.bg, color: o.color }}>{o.icon}</div>
            <div className="contact-info">
              <div className="contact-name">{o.name}</div>
              <div className="contact-num">{o.number}</div>
            </div>
            <button 
              onClick={() => handleCall(o)}
              className="call-pill" 
              style={{ background: o.color, border: 'none', cursor: 'pointer' }}
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81 19.79 19.79 0 01.4 1.14 2 2 0 012.18 1h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.91 8.15a16 16 0 006.94 6.94l1.51-1.51a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/>
              </svg>
              CALL
            </button>
          </div>
        ))}

        <div className="sos-alert-note">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1A56DB" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
          </svg>
          <div>
            <p className="note-title">AI-Powered Emergency Calls</p>
            <p className="note-sub">When you click CALL, you'll speak to our AI assistant. It will understand your emergency, classify it with ML, and provide immediate assistance.</p>
          </div>
        </div>
      </div>

      {/* Voice Call Modal */}
      {voiceCallActive && (
        <VoiceCall
          onClose={() => {
            setVoiceCallActive(false)
            setSelectedService(null)
          }}
          showToast={showToast}
          settings={settings}
          serviceType={selectedService}
        />
      )}
    </div>
  )
}
