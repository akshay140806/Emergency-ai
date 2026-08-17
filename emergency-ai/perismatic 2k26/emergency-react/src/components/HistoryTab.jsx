import './HistoryTab.css'

const TC = { Police: '#1A56DB', Medical: '#059669', Fire: '#EA580C', General: '#DC2626' }
const ICON = {
  Police:  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>,
  Medical: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>,
  Fire:    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M8.5 14.5A2.5 2.5 0 0011 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 11-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 002.5 3z"/></svg>,
  General: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>,
}
const PC = { High: '#DC2626', Medium: '#D97706', Low: '#059669' }

export default function HistoryTab({ history, setHistory }) {
  const clear = () => {
    if (window.confirm('Clear all emergency history?')) {
      setHistory([]); localStorage.removeItem('guardian_history')
    }
  }

  return (
    <div className="history-tab">
      <div className="tab-topbar-row">
        <div>
          <p className="tab-eyebrow">INCIDENT LOG</p>
          <h2 className="tab-title">History</h2>
        </div>
        {history.length > 0 && <button className="clear-btn" onClick={clear}>Clear All</button>}
      </div>

      <div className="history-list">
        {history.length === 0 ? (
          <div className="empty-state">
            <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke={`#94A3B8`} strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/>
            </svg>
            <p>No incidents recorded</p>
            <span>Emergency alerts will appear here</span>
          </div>
        ) : history.map((item, i) => (
          <div key={item.id || i} className="history-item" style={{ '--c': TC[item.emergency_type] || '#DC2626' }}>
            <div className="history-icon" style={{ color: TC[item.emergency_type], background: TC[item.emergency_type] + '15' }}>
              {ICON[item.emergency_type] || ICON.General}
            </div>
            <div className="history-info">
              <div className="history-type">{item.emergency_type} Emergency</div>
              <div className="history-msg">{item.text?.slice(0, 50)}{item.text?.length > 50 ? '…' : ''}</div>
              <div className="history-time">{new Date(item.time).toLocaleString()}</div>
            </div>
            <span className="history-priority" style={{ color: PC[item.priority], background: PC[item.priority] + '18' }}>
              {item.priority}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}
