import './IncomingCall.css'

export default function IncomingCall({ call, onAccept, onDecline }) {
  return (
    <div className="call-overlay">
      <div className="call-screen">
        <div className="call-top">
          <p className="call-label">INCOMING EMERGENCY CALL</p>
          <div className="call-avatar">
            <div className="call-ring r1" />
            <div className="call-ring r2" />
            <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81a19.79 19.79 0 01-3.07-8.67A2 2 0 012.18 1h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.91 8.15a16 16 0 006.94 6.94l1.51-1.51a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/>
            </svg>
          </div>
          <h2 className="call-name">Emergency Caller</h2>
          <p className="call-msg">"{call.message}"</p>
        </div>

        <div className="call-actions">
          <div className="call-action-wrap">
            <button className="call-decline" onClick={onDecline}>
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
              </svg>
            </button>
            <span className="call-action-label">Decline</span>
          </div>
          <div className="call-action-wrap">
            <button className="call-accept" onClick={() => onAccept(call.message)}>
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81a19.79 19.79 0 01-3.07-8.67A2 2 0 012.18 1h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.91 8.15a16 16 0 006.94 6.94l1.51-1.51a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/>
              </svg>
            </button>
            <span className="call-action-label">Accept</span>
          </div>
        </div>
      </div>
    </div>
  )
}
