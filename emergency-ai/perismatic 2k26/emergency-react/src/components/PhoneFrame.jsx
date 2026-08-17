import { useEffect } from 'react'
import './PhoneFrame.css'

export default function PhoneFrame({ children }) {
  useEffect(() => {
    const tick = () => {
      const now = new Date()
      const h = now.getHours(), m = now.getMinutes().toString().padStart(2,'0')
      const el = document.getElementById('frameTime')
      if (el) el.textContent = `${h % 12 || 12}:${m}`
    }
    tick()
    const id = setInterval(tick, 1000)
    return () => clearInterval(id)
  }, [])

  return (
    <div className="frame-outer">
      <div className="frame-device">
        <div className="frame-side-btn left top" />
        <div className="frame-side-btn left mid" />
        <div className="frame-side-btn left bot" />
        <div className="frame-side-btn right" />
        <div className="frame-screen">
          <div className="frame-statusbar">
            <span className="frame-time" id="frameTime">9:41</span>
            <div className="frame-status-icons">
              <svg width="16" height="12" viewBox="0 0 16 12" fill="#0F172A">
                <rect x="0" y="4" width="3" height="8" rx="1" opacity="0.3"/>
                <rect x="4" y="2.5" width="3" height="9.5" rx="1" opacity="0.5"/>
                <rect x="8" y="1" width="3" height="11" rx="1" opacity="0.7"/>
                <rect x="12" y="0" width="3" height="12" rx="1"/>
              </svg>
              <svg width="25" height="12" viewBox="0 0 25 12" fill="none">
                <rect x="0.5" y="0.5" width="21" height="11" rx="3.5" stroke="#0F172A" strokeOpacity="0.35"/>
                <rect x="2" y="2" width="16" height="8" rx="2" fill="#1A56DB"/>
                <path d="M23 4.5V7.5C23.8 7.2 24.5 6.5 24.5 6C24.5 5.5 23.8 4.8 23 4.5Z" fill="#0F172A" fillOpacity="0.4"/>
              </svg>
            </div>
          </div>
          <div className="frame-content">{children}</div>
          <div className="frame-home-bar" />
        </div>
      </div>
    </div>
  )
}
