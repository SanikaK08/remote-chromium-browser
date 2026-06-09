import React, { useEffect, useRef, forwardRef, useImperativeHandle, useState } from 'react'

const BrowserView = forwardRef(({ sessionId }, ref) => {
  const wsRef = useRef(null)
  const imgRef = useRef(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!sessionId) {
      if (wsRef.current) wsRef.current.close()
      wsRef.current = null
      setLoading(true)
      return
    }

    setLoading(true)
    const ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws/frontend/' + sessionId)
    ws.onopen = () => console.log('ws open')
    ws.onmessage = (ev) => {
      try {
        const data = JSON.parse(ev.data)
        if (data.type === 'frame') {
          if (imgRef.current) imgRef.current.src = data.data
          setLoading(false)
        }
      } catch(e){ console.warn(e) }
    }
    ws.onclose = () => setLoading(true)
    ws.onerror = () => setLoading(true)
    wsRef.current = ws

    return () => { ws.close() }
  }, [sessionId])

  useImperativeHandle(ref, () => ({
    send: (obj) => { if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) wsRef.current.send(JSON.stringify(obj)) }
  }))

  const handleClick = (e) => {
    if (!imgRef.current || !sessionId) return
    const rect = imgRef.current.getBoundingClientRect()
    const x = Math.floor((e.clientX - rect.left) * (imgRef.current.naturalWidth / rect.width))
    const y = Math.floor((e.clientY - rect.top) * (imgRef.current.naturalHeight / rect.height))
    const payload = { type: 'event', event: { action: 'click', x, y } }
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) wsRef.current.send(JSON.stringify(payload))
  }

  useEffect(() => {
    const img = imgRef.current
    if (!img || !sessionId) return

    const handleWheel = (e) => {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        e.preventDefault()
        const rect = img.getBoundingClientRect()
        const scale = img.naturalWidth / rect.width
        const payload = { type: 'event', event: { action: 'scroll', dx: e.deltaX * scale, dy: e.deltaY * scale } }
        wsRef.current.send(JSON.stringify(payload))
      }
    }
    img.addEventListener('wheel', handleWheel, { passive: false })
    return () => img.removeEventListener('wheel', handleWheel)
  }, [sessionId, loading])

  useEffect(()=>{
    const handleKey = (e) => {
      if (!sessionId || !wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return
      const payload = { type: 'event', event: { action: 'keypress', key: e.key } }
      wsRef.current.send(JSON.stringify(payload))
    }
    window.addEventListener('keydown', handleKey)
    return ()=> window.removeEventListener('keydown', handleKey)
  }, [sessionId])

  return (
    <div style={{width:'100%'}}>
      {loading ? (
        <div style={{display:'flex',alignItems:'center',justifyContent:'center',height:480}}>
          <div style={{textAlign:'center'}}>
            <div className="spinner" />
            <div className="muted" style={{marginTop:8}}>Waiting for frames...</div>
          </div>
        </div>
      ) : (
        <img ref={imgRef} onClick={handleClick} alt="browser" style={{ maxWidth: '100%', height:'auto', display:'block', cursor:'crosshair' }} />
      )}
    </div>
  )
})

export default BrowserView
