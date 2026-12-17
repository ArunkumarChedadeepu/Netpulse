import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './styles.css'

function StatusBadge({ status }) {
  return <span className={`badge ${status}`}>{status}</span>
}

function App() {
  const [devices, setDevices] = useState([])
  const [alerts, setAlerts] = useState([])
  const [health, setHealth] = useState(null)

  useEffect(() => {
    Promise.all([
      fetch('/api/devices').then((response) => response.json()),
      fetch('/api/alerts').then((response) => response.json()),
      fetch('/api/health').then((response) => response.json()),
    ]).then(([deviceData, alertData, healthData]) => {
      setDevices(deviceData)
      setAlerts(alertData)
      setHealth(healthData)
    }).catch(() => setHealth({ status: 'unreachable' }))
  }, [])

  const online = devices.filter((device) => device.status === 'online').length

  return (
    <main>
      <header>
        <div className="brand"><span className="brand-mark">N</span><strong>NetPulse</strong></div>
        <StatusBadge status={health?.status === 'healthy' ? 'online' : 'warning'} />
      </header>

      <section className="summary">
        <div><span>Managed devices</span><strong>{devices.length}</strong></div>
        <div><span>Healthy devices</span><strong>{online}</strong></div>
        <div><span>Active alerts</span><strong>{alerts.length}</strong></div>
      </section>

      <section className="workspace">
        <div className="panel devices-panel">
          <div className="panel-heading"><h2>Network inventory</h2><span>{devices.length} devices</span></div>
          <table>
            <thead><tr><th>Device</th><th>Address</th><th>Type</th><th>CPU</th><th>Status</th></tr></thead>
            <tbody>
              {devices.map((device) => (
                <tr key={device.id}>
                  <td><strong>{device.hostname}</strong></td>
                  <td>{device.address}</td>
                  <td>{device.type}</td>
                  <td><span className="cpu"><i style={{ width: `${device.cpu}%` }} /></span>{device.cpu}%</td>
                  <td><StatusBadge status={device.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <aside className="panel alerts-panel">
          <div className="panel-heading"><h2>Recent alerts</h2></div>
          {alerts.map((alert) => (
            <article className="alert" key={alert.id}>
              <StatusBadge status={alert.severity} />
              <strong>{alert.device}</strong>
              <p>{alert.message}</p>
              <time>{new Date(alert.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</time>
            </article>
          ))}
        </aside>
      </section>
    </main>
  )
}

createRoot(document.getElementById('root')).render(<App />)
