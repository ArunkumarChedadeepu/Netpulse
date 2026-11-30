import { useCallback, useEffect, useState, type FormEvent } from 'react'
import {
  createDevice,
  getAlerts,
  getDevices,
  getHealth,
  updateDeviceStatus,
  type Alert,
  type Device,
  type DeviceStatus,
  type DeviceType,
  type Health,
} from './api/devices'
import './App.css'

const initialForm = {
  device_id: '',
  name: '',
  device_type: 'router' as DeviceType,
  ip_address: '',
  status: 'online' as DeviceStatus,
  location: '',
}

async function fetchDashboard() {
  const [devices, alerts, health] = await Promise.all([
    getDevices(),
    getAlerts(),
    getHealth(),
  ])
  return { devices, alerts, health }
}

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [health, setHealth] = useState<Health | null>(null)
  const [form, setForm] = useState(initialForm)
  const [loading, setLoading] = useState(true)
  const [dashboardError, setDashboardError] = useState('')
  const [actionError, setActionError] = useState('')
  const [notice, setNotice] = useState('')
  const [saving, setSaving] = useState(false)
  const [updatingDevice, setUpdatingDevice] = useState<string | null>(null)

  const refreshDashboard = useCallback(async () => {
    setLoading(true)
    setDashboardError('')
    try {
      const dashboard = await fetchDashboard()
      setDevices(dashboard.devices)
      setAlerts(dashboard.alerts)
      setHealth(dashboard.health)
    } catch (error) {
      setDashboardError(
        error instanceof Error ? error.message : 'Unable to load the dashboard.',
      )
      setHealth(null)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let cancelled = false
    async function loadInitialDashboard() {
      try {
        const dashboard = await fetchDashboard()
        if (cancelled) return
        setDevices(dashboard.devices)
        setAlerts(dashboard.alerts)
        setHealth(dashboard.health)
      } catch (error) {
        if (cancelled) return
        setDashboardError(
          error instanceof Error ? error.message : 'Unable to load the dashboard.',
        )
        setHealth(null)
      } finally {
        if (!cancelled) setLoading(false)
      }
    }

    void loadInitialDashboard()
    return () => {
      cancelled = true
    }
  }, [])

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setSaving(true)
    setActionError('')
    setNotice('')
    try {
      const created = await createDevice({
        ...form,
        device_id: form.device_id.trim(),
        name: form.name.trim(),
        ip_address: form.ip_address.trim(),
        location: form.location.trim() || null,
      })
      setDevices((current) => [...current, created])
      setForm(initialForm)
      setNotice(`${created.name} was added to the inventory.`)
    } catch (error) {
      setActionError(
        error instanceof Error ? error.message : 'Unable to register the device.',
      )
    } finally {
      setSaving(false)
    }
  }

  async function handleStatusChange(device: Device) {
    const nextStatus: DeviceStatus =
      device.status === 'online' ? 'offline' : 'online'
    setUpdatingDevice(device.device_id)
    setActionError('')
    setNotice('')
    try {
      const updated = await updateDeviceStatus(device.device_id, nextStatus)
      setDevices((current) =>
        current.map((item) =>
          item.device_id === updated.device_id ? updated : item,
        ),
      )
      setAlerts(await getAlerts())
      setNotice(`${updated.name} is now ${updated.status}.`)
    } catch (error) {
      setActionError(
        error instanceof Error ? error.message : 'Unable to update device status.',
      )
    } finally {
      setUpdatingDevice(null)
    }
  }

  const onlineCount = devices.filter((device) => device.status === 'online').length

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Netpulse home">
          <span className="brand-mark" aria-hidden="true">N</span>
          <span>netpulse<span className="brand-period">.</span></span>
        </a>
        <div className="api-status" role="status">
          <span className={`status-dot ${health?.status === 'ok' ? 'is-online' : ''}`} />
          API {health?.status === 'ok' ? 'connected' : 'unavailable'}
        </div>
      </header>

      <section className="page-heading">
        <div>
          <p className="eyebrow">NETWORK OPERATIONS</p>
          <h1>Device overview</h1>
          <p className="page-subtitle">Monitor and manage the devices in your network.</p>
        </div>
        <button className="button button-secondary refresh-button" onClick={() => void refreshDashboard()}>
          <span aria-hidden="true">↻</span> Refresh
        </button>
      </section>

      {dashboardError && (
        <div className="notice notice-error" role="alert">
          <span>{dashboardError}</span>
          <button className="text-button" onClick={() => void refreshDashboard()}>Try again</button>
        </div>
      )}
      {actionError && <div className="notice notice-error" role="alert">{actionError}</div>}
      {notice && <div className="notice notice-success" role="status">{notice}</div>}

      <section className="metrics" aria-label="Network summary">
        <article className="metric-card">
          <div className="metric-icon icon-violet" aria-hidden="true">◈</div>
          <div><p>Total devices</p><strong>{loading ? '—' : devices.length}</strong></div>
          <span className="metric-caption">REGISTERED</span>
        </article>
        <article className="metric-card">
          <div className="metric-icon icon-green" aria-hidden="true">✓</div>
          <div><p>Online</p><strong>{loading ? '—' : onlineCount}</strong></div>
          <span className="metric-caption">HEALTHY</span>
        </article>
        <article className="metric-card">
          <div className="metric-icon icon-amber" aria-hidden="true">!</div>
          <div><p>Alerts</p><strong>{loading ? '—' : alerts.length}</strong></div>
          <span className="metric-caption">RECORDED</span>
        </article>
      </section>

      <div className="content-grid">
        <section className="panel inventory-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">YOUR NETWORK</p>
              <h2>Device inventory</h2>
            </div>
            <span className="count-pill">{devices.length} devices</span>
          </div>
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>DEVICE</th>
                  <th>TYPE</th>
                  <th>IP ADDRESS</th>
                  <th>STATUS</th>
                  <th><span className="visually-hidden">Actions</span></th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                  <tr><td className="empty-state" colSpan={5}>Loading devices…</td></tr>
                ) : devices.length === 0 ? (
                  <tr><td className="empty-state" colSpan={5}>No devices yet. Register your first device to get started.</td></tr>
                ) : devices.map((device) => (
                  <tr key={device.device_id}>
                    <td>
                      <div className="device-name">{device.name}</div>
                      <div className="device-id">{device.device_id}{device.location ? ` · ${device.location}` : ''}</div>
                    </td>
                    <td><span className="type-label">{device.device_type}</span></td>
                    <td className="ip-address">{device.ip_address}</td>
                    <td>
                      <span className={`status-pill ${device.status === 'online' ? 'pill-online' : 'pill-offline'}`}>
                        <span className="status-dot" />{device.status}
                      </span>
                    </td>
                    <td className="action-cell">
                      <button
                        className="text-button"
                        disabled={updatingDevice === device.device_id}
                        onClick={() => void handleStatusChange(device)}
                      >
                        {updatingDevice === device.device_id
                          ? 'Saving…'
                          : device.status === 'online' ? 'Set offline' : 'Set online'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="panel form-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">EXPAND YOUR NETWORK</p>
              <h2>Register a device</h2>
            </div>
            <span className="form-plus" aria-hidden="true">+</span>
          </div>
          <form onSubmit={(event) => void handleSubmit(event)}>
            <label>
              Device ID
              <input
                required
                value={form.device_id}
                onChange={(event) => setForm({ ...form, device_id: event.target.value })}
                placeholder="e.g. RTR-101"
              />
            </label>
            <label>
              Device name
              <input
                required
                value={form.name}
                onChange={(event) => setForm({ ...form, name: event.target.value })}
                placeholder="e.g. Branch Router"
              />
            </label>
            <div className="form-row">
              <label>
                Device type
                <select
                  value={form.device_type}
                  onChange={(event) => setForm({ ...form, device_type: event.target.value as DeviceType })}
                >
                  <option value="router">Router</option>
                  <option value="switch">Switch</option>
                  <option value="server">Server</option>
                </select>
              </label>
              <label>
                Initial status
                <select
                  value={form.status}
                  onChange={(event) => setForm({ ...form, status: event.target.value as DeviceStatus })}
                >
                  <option value="online">Online</option>
                  <option value="offline">Offline</option>
                </select>
              </label>
            </div>
            <label>
              IPv4 address
              <input
                required
                inputMode="decimal"
                value={form.ip_address}
                onChange={(event) => setForm({ ...form, ip_address: event.target.value })}
                placeholder="192.168.10.1"
                pattern="(?:[0-9]{1,3}\.){3}[0-9]{1,3}"
                title="Enter an IPv4 address"
              />
            </label>
            <label>
              Location <span className="optional-label">OPTIONAL</span>
              <input
                value={form.location}
                onChange={(event) => setForm({ ...form, location: event.target.value })}
                placeholder="e.g. North wing"
              />
            </label>
            <button className="button button-primary submit-button" type="submit" disabled={saving}>
              {saving ? 'Registering…' : 'Register device'} <span aria-hidden="true">→</span>
            </button>
          </form>
        </section>
      </div>

      <section className="panel alerts-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">RECENT EVENTS</p>
            <h2>Alerts</h2>
          </div>
          <span className="count-pill">{alerts.length} alerts</span>
        </div>
        {loading ? (
          <p className="alerts-empty">Loading alerts…</p>
        ) : alerts.length === 0 ? (
          <p className="alerts-empty">No active alerts. Your network is looking good.</p>
        ) : (
          <ul className="alert-list">
            {alerts.map((alert, index) => (
              <li className="alert-item" key={`${alert.device_id}-${alert.timestamp}-${index}`}>
                <span className="alert-indicator" aria-hidden="true">!</span>
                <div><strong>{alert.device_id}</strong><p>{alert.message}</p></div>
                <time dateTime={alert.timestamp}>{new Date(alert.timestamp).toLocaleString()}</time>
              </li>
            ))}
          </ul>
        )}
      </section>

      <footer className="footer">
        <span>NETPULSE DEVICE API</span>
        <span>Network visibility, at a glance.</span>
      </footer>
    </main>
  )
}

export default App
