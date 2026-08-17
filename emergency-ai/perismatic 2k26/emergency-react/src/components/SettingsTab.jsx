import { useState } from 'react'
import './SettingsTab.css'

const Toggle = ({ checked, onChange }) => (
  <div className={`s-toggle ${checked ? 'on' : ''}`} onClick={() => onChange(!checked)}>
    <div className="s-thumb" />
  </div>
)

export default function SettingsTab({ settings, setSettings, showToast }) {
  const [local, setLocal] = useState({ ...settings })
  const set = (k, v) => setLocal(p => ({ ...p, [k]: v }))

  const save = () => {
    setSettings(local)
    localStorage.setItem('guardian_settings', JSON.stringify(local))
    showToast('Settings saved', 'success')
  }

  const initials = (local.name || 'U').split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)

  return (
    <div className="settings-tab">
      <div className="tab-topbar">
        <p className="tab-eyebrow">CONFIGURATION</p>
        <h2 className="tab-title">Settings</h2>
      </div>

      <div className="settings-scroll">

        {/* Profile */}
        <div className="s-section">
          <p className="s-label">PROFILE</p>
          <div className="profile-card">
            <div className="profile-avatar">{initials}</div>
            <div className="profile-fields">
              <input
                value={local.name}
                onChange={e => set('name', e.target.value)}
                placeholder="Your Name"
              />
              <input
                value={local.phone}
                onChange={e => set('phone', e.target.value)}
                placeholder="Your Phone Number"
                type="tel"
              />
            </div>
          </div>
        </div>

        {/* Language */}
        <div className="s-section">
          <p className="s-label">LANGUAGE</p>
          <div className="s-card">
            <div className="lang-pills">
              {[['both','Tamil + English'],['english','English'],['tamil','Tamil']].map(([v, l]) => (
                <button
                  key={v}
                  className={`lang-pill ${local.language === v ? 'active' : ''}`}
                  onClick={() => set('language', v)}
                >
                  {l}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Preferences */}
        <div className="s-section">
          <p className="s-label">PREFERENCES</p>
          <div className="s-card">
            {[
              { key: 'sound',     label: 'Sound Alerts',  sub: 'Play alert sound on SOS' },
              { key: 'vibration', label: 'Vibration',     sub: 'Vibrate on emergency trigger' },
              { key: 'location',  label: 'Auto Location', sub: 'Attach GPS coordinates to alerts' },
            ].map(({ key, label, sub }) => (
              <div key={key} className="s-row">
                <div>
                  <div className="s-row-label">{label}</div>
                  <div className="s-row-sub">{sub}</div>
                </div>
                <Toggle checked={local[key]} onChange={v => set(key, v)} />
              </div>
            ))}
          </div>
        </div>

        {/* Medical */}
        <div className="s-section">
          <p className="s-label">MEDICAL INFORMATION</p>
          <div className="s-card">
            <div className="s-field">
              <label>Blood Group</label>
              <select value={local.bloodGroup} onChange={e => set('bloodGroup', e.target.value)}>
                <option value="">Select Blood Group</option>
                {['A+','A-','B+','B-','O+','O-','AB+','AB-'].map(g => (
                  <option key={g} value={g}>{g}</option>
                ))}
              </select>
            </div>
            <div className="s-field">
              <label>Medical Conditions</label>
              <textarea
                value={local.medical}
                onChange={e => set('medical', e.target.value)}
                placeholder="Allergies, medications, conditions..."
                rows={3}
              />
            </div>
          </div>
        </div>

        {/* SOS Alert Info */}
        <div className="s-section">
          <p className="s-label">SOS ALERT</p>
          <div className="alert-info-card">
            <div className="alert-info-icon">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#059669" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <polyline points="20 6 9 17 4 12"/>
              </svg>
            </div>
            <div>
              <p className="alert-info-title">SMS Alerts Active</p>
              <p className="alert-info-sub">
                When SOS is triggered, an automatic SMS alert is sent to the emergency contact immediately.
              </p>
            </div>
          </div>
        </div>

        {/* About */}
        <div className="s-section">
          <p className="s-label">ABOUT</p>
          <div className="about-card">
            <div className="about-logo">
              <div className="brand-icon-sm">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="white">
                  <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
                </svg>
              </div>
              <span>GUARDIAN</span>
            </div>
            <p className="about-desc">Emergency Response System</p>
            <p className="about-ver">v1.0.0 · Powered by FastAPI + AI</p>
          </div>
        </div>

        <button className="save-btn" onClick={save}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M19 21H5a2 2 0 01-2-2V5a2 2 0 012-2h11l5 5v11a2 2 0 01-2 2z"/>
            <polyline points="17 21 17 13 7 13 7 21"/>
            <polyline points="7 3 7 8 15 8"/>
          </svg>
          SAVE SETTINGS
        </button>
      </div>
    </div>
  )
}
