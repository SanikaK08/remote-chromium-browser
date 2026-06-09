import React, { useState, useRef } from 'react'
import BrowserView from './BrowserView'

export default function App(){
  const [session, setSession] = useState(null)
  const [url, setUrl] = useState('https://www.google.com')
  const [status, setStatus] = useState('idle')
  const viewRef = useRef()

  const start = async () => {
    setStatus('starting')
    const res = await fetch('/browser/start', { method: 'POST' })
    const j = await res.json()
    setSession(j.session_id)
    setStatus('running')
  }

  const stop = async () => {
    if(!session) return
    setStatus('stopping')
    await fetch('/browser/stop', { method: 'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ session_id: session }) })
    setSession(null)
    setStatus('idle')
  }

  const navigate = async () => {
    if (viewRef.current) viewRef.current.send({ type: 'event', event: { action: 'navigate', url } })
  }

  return (
    <div className="app">
      <div className="header">
        <div className="brand">
          <div className="logo">BR</div>
          <div>
            <div style={{fontWeight:700}}>Browser Remote</div>
            <div className="muted">Remote headless browser in Docker (MVP)</div>
          </div>
        </div>
        <div className="controls">
          <div className="status">{status}</div>
          <button onClick={start} className="primary" disabled={!!session}>Start</button>
          <button onClick={stop} disabled={!session}>Stop</button>
        </div>
      </div>

      <div className="viewer">
        <div className="viewer-top">
          <div style={{display:'flex',gap:8}}>
            <input type="text" value={url} onChange={e=>setUrl(e.target.value)} style={{minWidth:380}} />
            <button onClick={navigate} disabled={!session}>Go</button>
            <div className="muted" style={{marginLeft:8}}>Session: {session || '—'}</div>
          </div>
          <div className="toolbar">
            <div className="muted">FPS: 2</div>
            <div className="muted">Latency: ~500ms</div>
          </div>
        </div>

        <div className="screen-wrap">
          <BrowserView sessionId={session} ref={viewRef} />
        </div>
      </div>
    </div>
  )
}
