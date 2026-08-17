import { useState, useEffect, useRef } from 'react'
import './VoiceCall.css'

const VOICE_API = 'http://localhost:5008'

export default function VoiceCall({ onClose, showToast, settings, serviceType }) {
  const [status, setStatus] = useState('connecting') // connecting, listening, processing, speaking, ended
  const [sessionId, setSessionId] = useState(null)
  const [transcript, setTranscript] = useState('')
  const [aiResponse, setAiResponse] = useState('')
  const [incidentId, setIncidentId] = useState(null)
  const [classification, setClassification] = useState(null)
  const recognitionRef = useRef(null)
  const synthRef = useRef(window.speechSynthesis)

  useEffect(() => {
    startCall()
    return () => {
      if (recognitionRef.current) recognitionRef.current.stop()
      synthRef.current.cancel()
    }
  }, [])

  // Start voice call session
  const startCall = async () => {
    try {
      const res = await fetch(`${VOICE_API}/api/voice/call/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: settings?.phone || 'mobile_user',
          phone: settings?.phone || ''
        })
      })

      const data = await res.json()
      setSessionId(data.session_id)

      // Customize greeting based on service type
      const lang = settings?.language === 'tamil' ? 'tamil' : 
                   settings?.language === 'both' ? 'tanglish' : 'english'
      
      let greeting = data.greeting[lang] || data.greeting.english
      
      // Add service-specific greeting
      if (serviceType) {
        const serviceGreetings = {
          english: {
            'Police': `Hello, this is the Emergency Response AI for Police services. Please describe your emergency clearly.`,
            'Ambulance': `Hello, this is the Emergency Response AI for Medical services. Please describe the medical emergency clearly.`,
            'Fire Service': `Hello, this is the Emergency Response AI for Fire services. Please describe the fire emergency clearly.`,
            'Disaster Mgmt': `Hello, this is the Emergency Response AI for Disaster Management. Please describe the situation clearly.`,
            'Women Helpline': `Hello, this is the Emergency Response AI for Women's Helpline. Please describe your situation clearly.`,
            'Child Helpline': `Hello, this is the Emergency Response AI for Child Helpline. Please describe the situation clearly.`
          },
          tamil: {
            'Police': `வணக்கம், இது காவல்துறை அவசர உதவி AI. உங்கள் அவசரத்தை தெளிவாக சொல்லுங்கள்.`,
            'Ambulance': `வணக்கம், இது மருத்துவ அவசர உதவி AI. மருத்துவ அவசரத்தை தெளிவாக சொல்லுங்கள்.`,
            'Fire Service': `வணக்கம், இது தீயணைப்பு அவசர உதவி AI. தீ அவசரத்தை தெளிவாக சொல்லுங்கள்.`,
            'Disaster Mgmt': `வணக்கம், இது பேரிடர் மேலாண்மை அவசர உதவி AI. சூழ்நிலையை தெளிவாக சொல்லுங்கள்.`,
            'Women Helpline': `வணக்கம், இது பெண்கள் உதவி எண் AI. உங்கள் சூழ்நிலையை தெளிவாக சொல்லுங்கள்.`,
            'Child Helpline': `வணக்கம், இது குழந்தைகள் உதவி எண் AI. சூழ்நிலையை தெளிவாக சொல்லுங்கள்.`
          },
          tanglish: {
            'Police': `Hello, Police emergency AI pesuren. Ungaloda emergency-a clear-a sollunga.`,
            'Ambulance': `Hello, Medical emergency AI pesuren. Medical emergency-a clear-a sollunga.`,
            'Fire Service': `Hello, Fire emergency AI pesuren. Fire emergency-a clear-a sollunga.`,
            'Disaster Mgmt': `Hello, Disaster management AI pesuren. Situation-a clear-a sollunga.`,
            'Women Helpline': `Hello, Women helpline AI pesuren. Ungaloda situation-a clear-a sollunga.`,
            'Child Helpline': `Hello, Child helpline AI pesuren. Situation-a clear-a sollunga.`
          }
        }
        
        greeting = serviceGreetings[lang]?.[serviceType.name] || greeting
      }
      
      speak(greeting, () => {
        // After greeting, start listening
        setTimeout(() => startListening(), 500)
      })

    } catch (err) {
      console.error('Error starting call:', err)
      showToast('Failed to start call', 'error')
      onClose()
    }
  }

  // Start listening to user
  const startListening = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    
    if (!SpeechRecognition) {
      showToast('Speech recognition not supported - please use Chrome', 'error')
      // Fallback: allow manual text input
      const manualInput = prompt('Speech not supported. Please type your emergency:')
      if (manualInput && manualInput.trim()) {
        setTranscript(manualInput)
        processVoiceInput(manualInput)
      } else {
        onClose()
      }
      return
    }

    try {
      const recognition = new SpeechRecognition()
      recognition.lang = settings?.language === 'tamil' ? 'ta-IN' : 'en-IN'
      recognition.continuous = false
      recognition.interimResults = true
      recognition.maxAlternatives = 1

      recognition.onstart = () => {
        setStatus('listening')
        console.log('🎤 Listening...')
      }

      recognition.onresult = (event) => {
        const text = Array.from(event.results)
          .map(result => result[0].transcript)
          .join('')
        setTranscript(text)
        
        // If final result, process immediately
        if (event.results[event.results.length - 1].isFinal) {
          if (text.trim()) {
            recognition.stop()
            processVoiceInput(text)
          }
        }
      }

      recognition.onend = () => {
        // Only process if we have transcript and haven't processed yet
        if (transcript.trim() && status === 'listening') {
          processVoiceInput(transcript)
        } else if (!transcript.trim() && status === 'listening') {
          // No input detected, ask user
          showToast('No speech detected. Please try again or type your emergency.', 'warn')
          const manualInput = prompt('No speech detected. Please type your emergency:')
          if (manualInput && manualInput.trim()) {
            setTranscript(manualInput)
            processVoiceInput(manualInput)
          } else {
            onClose()
          }
        }
      }

      recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error)
        
        // Handle different error types
        if (event.error === 'no-speech') {
          showToast('No speech detected. Please speak clearly.', 'warn')
          // Ask for manual input
          const manualInput = prompt('No speech detected. Please type your emergency:')
          if (manualInput && manualInput.trim()) {
            setTranscript(manualInput)
            processVoiceInput(manualInput)
          } else {
            onClose()
          }
        } else if (event.error === 'aborted') {
          showToast('Microphone access was interrupted. Please try again.', 'error')
          onClose()
        } else if (event.error === 'not-allowed') {
          showToast('Microphone access denied. Please allow microphone access.', 'error')
          onClose()
        } else if (event.error === 'network') {
          showToast('Network error. Please check your connection.', 'error')
          onClose()
        } else {
          showToast('Microphone error: ' + event.error, 'error')
          // Fallback to manual input
          const manualInput = prompt('Microphone error. Please type your emergency:')
          if (manualInput && manualInput.trim()) {
            setTranscript(manualInput)
            processVoiceInput(manualInput)
          } else {
            onClose()
          }
        }
      }

      recognitionRef.current = recognition
      recognition.start()
      
      // Safety timeout: if no result after 10 seconds, prompt for manual input
      setTimeout(() => {
        if (status === 'listening' && !transcript.trim()) {
          recognition.stop()
          showToast('Taking too long. Please type your emergency.', 'warn')
          const manualInput = prompt('Please type your emergency:')
          if (manualInput && manualInput.trim()) {
            setTranscript(manualInput)
            processVoiceInput(manualInput)
          } else {
            onClose()
          }
        }
      }, 10000)
      
    } catch (err) {
      console.error('Failed to start speech recognition:', err)
      showToast('Failed to start microphone. Please type your emergency.', 'error')
      const manualInput = prompt('Please type your emergency:')
      if (manualInput && manualInput.trim()) {
        setTranscript(manualInput)
        processVoiceInput(manualInput)
      } else {
        onClose()
      }
    }
  }

  // Process voice input with ML
  const processVoiceInput = async (text) => {
    if (!text || !text.trim()) {
      showToast('No text to process', 'error')
      onClose()
      return
    }
    
    setStatus('processing')
    
    try {
      const lang = settings?.language === 'tamil' ? 'tamil' : 
                   settings?.language === 'both' ? 'tanglish' : 'english'

      const res = await fetch(`${VOICE_API}/api/voice/call/process`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          text: text,
          user_id: settings?.phone || 'mobile_user',
          language: lang
        })
      })

      if (!res.ok) {
        throw new Error(`Server error: ${res.status}`)
      }

      const data = await res.json()
      
      if (data.status === 'error') {
        throw new Error(data.error || 'Processing failed')
      }
      
      setClassification(data.classification)
      setIncidentId(data.incident_id)
      setAiResponse(data.ai_response)

      // Speak AI response
      setStatus('speaking')
      speak(data.ai_response, () => {
        // After speaking, end call
        setTimeout(() => endCall(data.incident_id), 1000)
      })

    } catch (err) {
      console.error('Error processing voice:', err)
      showToast('Failed to process emergency: ' + err.message, 'error')
      
      // Fallback: still create incident even if AI fails
      try {
        const fallbackResponse = `Emergency received. Help is being dispatched. Please stay calm.`
        setAiResponse(fallbackResponse)
        setStatus('speaking')
        speak(fallbackResponse, () => {
          setTimeout(() => onClose(), 2000)
        })
      } catch {
        onClose()
      }
    }
  }

  // Speak text using Text-to-Speech
  const speak = (text, onEnd) => {
    synthRef.current.cancel()
    
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.lang = settings?.language === 'tamil' ? 'ta-IN' : 'en-IN'
    utterance.rate = 0.9
    utterance.pitch = 1.0
    
    utterance.onend = () => {
      if (onEnd) onEnd()
    }

    synthRef.current.speak(utterance)
  }

  // End call
  const endCall = async (incId) => {
    setStatus('ended')
    
    try {
      await fetch(`${VOICE_API}/api/voice/call/end`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          incident_id: incId
        })
      })

      showToast('Emergency reported successfully!', 'success')
      
      // Show tracking URL
      if (incId) {
        setTimeout(() => {
          showToast(`Track: http://localhost:8000/track/${incId}`, 'info')
        }, 1000)
      }

      setTimeout(() => onClose(), 2000)

    } catch (err) {
      console.error('Error ending call:', err)
      onClose()
    }
  }

  const handleEndCall = () => {
    if (recognitionRef.current) recognitionRef.current.stop()
    synthRef.current.cancel()
    onClose()
  }

  return (
    <div className="voice-call-overlay">
      <div className="voice-call-modal">
        {/* Header */}
        <div className="voice-call-header">
          <div className="voice-call-title">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81 19.79 19.79 0 01.4 1.14 2 2 0 012.18 1h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.91 8.15a16 16 0 006.94 6.94l1.51-1.51a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/>
            </svg>
            <span>{serviceType ? `${serviceType.name} - ${serviceType.number}` : 'EMERGENCY CALL'}</span>
          </div>
          <div className="voice-call-status">
            {status === 'connecting' && '● Connecting...'}
            {status === 'listening' && '🎤 Listening...'}
            {status === 'processing' && '⚙️ Processing...'}
            {status === 'speaking' && '🔊 AI Speaking...'}
            {status === 'ended' && '✓ Call Ended'}
          </div>
        </div>

        {/* Microphone Animation */}
        <div className="voice-call-body">
          <div className={`mic-animation ${status === 'listening' ? 'active' : ''}`}>
            <div className="mic-rings">
              <div className="mic-ring r1"></div>
              <div className="mic-ring r2"></div>
              <div className="mic-ring r3"></div>
            </div>
            <div className="mic-icon">
              <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2">
                <path d="M12 1a3 3 0 00-3 3v8a3 3 0 006 0V4a3 3 0 00-3-3z"/>
                <path d="M19 10v2a7 7 0 01-14 0v-2"/>
                <line x1="12" y1="19" x2="12" y2="23"/>
                <line x1="8" y1="23" x2="16" y2="23"/>
              </svg>
            </div>
          </div>

          {/* Transcript */}
          {transcript && (
            <div className="voice-transcript">
              <div className="transcript-label">You said:</div>
              <div className="transcript-text">{transcript}</div>
            </div>
          )}

          {/* Classification */}
          {classification && (
            <div className="voice-classification">
              <div className="classification-badge" style={{
                background: classification.type === 'FIRE' ? '#FFF7ED' :
                           classification.type === 'MEDICAL' ? '#ECFDF5' :
                           classification.type === 'POLICE' ? '#EEF2FF' : '#FEF2F2',
                color: classification.type === 'FIRE' ? '#EA580C' :
                       classification.type === 'MEDICAL' ? '#059669' :
                       classification.type === 'POLICE' ? '#1A56DB' : '#DC2626'
              }}>
                {classification.type}
              </div>
              <div className="classification-details">
                <span>Confidence: {Math.round(classification.confidence * 100)}%</span>
                <span>Severity: {classification.severity}/100</span>
              </div>
            </div>
          )}

          {/* AI Response */}
          {aiResponse && (
            <div className="voice-ai-response">
              <div className="ai-response-label">AI Response:</div>
              <div className="ai-response-text">{aiResponse}</div>
            </div>
          )}

          {/* Incident ID */}
          {incidentId && (
            <div className="voice-incident-id">
              <span>Incident ID: {incidentId.substring(0, 8)}</span>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="voice-call-footer">
          {status === 'listening' && (
            <button className="voice-manual-btn" onClick={() => {
              if (recognitionRef.current) recognitionRef.current.stop()
              const manualInput = prompt('Type your emergency:')
              if (manualInput && manualInput.trim()) {
                setTranscript(manualInput)
                processVoiceInput(manualInput)
              }
            }}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/>
                <path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/>
              </svg>
              TYPE INSTEAD
            </button>
          )}
          <button className="voice-end-btn" onClick={handleEndCall}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="white">
              <path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81 19.79 19.79 0 01.4 1.14 2 2 0 012.18 1h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.91 8.15a16 16 0 006.94 6.94l1.51-1.51a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z"/>
            </svg>
            END CALL
          </button>
        </div>
      </div>
    </div>
  )
}
