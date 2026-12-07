import { useEffect, useState, type FormEvent } from 'react'
import './App.css'
import { LoginPage } from './LoginPage'

type DeviceStatus = 'online' | 'offline'
type DeviceType = 'router' | 'switch' | 'server'

interface Device {
  device_id: string
  name: string
  device_type: DeviceType
  ip_address: string
  status: DeviceStatus
}

interface DeviceSummary {
  total_devices: number
  online_count: number
  offline_count: number
}

interface DeviceInput {
  name: string
  device_type: DeviceType
  ip_address: string
}

interface Analytics {
  total_alerts: number
  by_type: { device_type: DeviceType; online: number; offline: number }[]
  repeated_alert_devices: { device_id: string; name: string; alert_count: number }[]
  latest_alerts: { id: number; device_id: string; name: string; message: string; timestamp: string }[]
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null
}

function isAnalytics(value: unknown): value is Analytics {
  return isRecord(value) && typeof value.total_alerts === 'number' &&
    Array.isArray(value.by_type) && value.by_type.every((item: unknown) =>
      isRecord(item) && (item.device_type === 'router' || item.device_type === 'switch' || item.device_type === 'server') &&
      typeof item.online === 'number' && typeof item.offline === 'number') &&
    Array.isArray(value.repeated_alert_devices) && value.repeated_alert_devices.every((item: unknown) =>
      isRecord(item) && typeof item.device_id === 'string' && typeof item.name === 'string' && typeof item.alert_count === 'number') &&
    Array.isArray(value.latest_alerts) && value.latest_alerts.every((item: unknown) =>
      isRecord(item) && typeof item.id === 'number' && typeof item.device_id === 'string' &&
      typeof item.name === 'string' && typeof item.message === 'string' && typeof item.timestamp === 'string')
}

function isDevice(value: unknown): value is Device {
  if (!isRecord(value)) return false
  return (
    typeof value.device_id === 'string' &&
    typeof value.name === 'string' &&
    (value.device_type === 'router' ||
      value.device_type === 'switch' ||
      value.device_type === 'server') &&
    typeof value.ip_address === 'string' &&
    (value.status === 'online' || value.status === 'offline')
  )
}

async function apiRequest(path: string, token: string | null, options?: RequestInit): Promise<unknown> {
  const headers = {
    ...options?.headers,
  } as Record<string, string>
  
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const response = await fetch(path, { ...options, headers })
  if (!response.headers.get('content-type')?.includes('application/json')) {
    throw new Error(
      response.ok
        ? 'The device API returned an invalid response.'
        : `The device API returned HTTP ${response.status}.`,
    )
  }
  const payload: unknown = await response.json()
  if (!response.ok) {
    let message = `The device API returned HTTP ${response.status}.`
    if (isRecord(payload) && typeof payload.detail === 'string') {
      message = payload.detail
    } else if (isRecord(payload) && Array.isArray(payload.detail)) {
      const details = payload.detail
        .filter(isRecord)
        .map((item) => typeof item.msg === 'string' ? item.msg : '')
        .filter(Boolean)
      if (details.length) message = details.join('; ')
    }
    throw new Error(message)
  }
  return payload
}

function isValidIPv4(value: string): boolean {
  const parts = value.split('.')
  return parts.length === 4 && parts.every(
    (part) => /^(0|[1-9]\d{0,2})$/.test(part) && Number(part) <= 255,
  )
}

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [userRole, setUserRole] = useState<string | null>(null)
  const [token, setToken] = useState<string | null>(null)

  useEffect(() => {
    const storedToken = localStorage.getItem('token')
    const storedRole = localStorage.getItem('role')
    if (storedToken && storedRole) {
      setToken(storedToken)
      setUserRole(storedRole)
      setIsAuthenticated(true)
    }
  }, [])

  if (!isAuthenticated) {
    return <LoginPage onLoginSuccess={(newToken, role) => {
      setToken(newToken)
      setUserRole(role)
      setIsAuthenticated(true)
    }} />
  }

  return <Dashboard token={token} userRole={userRole} onLogout={() => {
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    setIsAuthenticated(false)
    setToken(null)
    setUserRole(null)
  }} />
}

function Dashboard({ token, userRole, onLogout }: { token: string | null; userRole: string | null; onLogout: () => void }) {
  const [devices, setDevices] = useState<Device[]>([])
  const [summary, setSummary] = useState<DeviceSummary | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [summaryError, setSummaryError] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [deviceType, setDeviceType] = useState('')
  const [refresh, setRefresh] = useState(0)
  const [showForm, setShowForm] = useState(false)
  const [name, setName] = useState('')
  const [formType, setFormType] = useState<DeviceType>('router')
  const [ipAddress, setIpAddress] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [formError, setFormError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)
  const [analytics, setAnalytics] = useState<Analytics | null>(null)
  const [analyticsLoading, setAnalyticsLoading] = useState(true)
  const [analyticsError, setAnalyticsError] = useState<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    async function loadAnalytics() {
      setAnalyticsLoading(true)
      setAnalyticsError(null)
      try {
        const payload = await apiRequest('/analytics/devices', token, { signal: controller.signal })
        if (!isAnalytics(payload)) throw new Error('The analytics API returned an invalid response.')
        if (!controller.signal.aborted) setAnalytics(payload)
      } catch (loadError) {
        if (controller.signal.aborted) return
        setAnalytics(null)
        setAnalyticsError(loadError instanceof Error ? loadError.message : 'Unable to load analytics.')
      } finally {
        if (!controller.signal.aborted) setAnalyticsLoading(false)
      }
    }
    void loadAnalytics()
    return () => controller.abort()
  }, [refresh, token])

  useEffect(() => {
    const controller = new AbortController()

    async function loadDevices() {
      setIsLoading(true)
      setError(null)
      try {
        const params = new URLSearchParams()
        if (search.trim()) params.set('search', search.trim())
        if (status) params.set('status', status)
        if (deviceType) params.set('device_type', deviceType)
        const query = params.toString()
        const payload = await apiRequest(`/devices${query ? `?${query}` : ''}`, token, {
          signal: controller.signal,
        })
        if (!Array.isArray(payload)) {
          throw new Error('The device API returned an invalid response.')
        }

        const records: Device[] = []
        for (const item of payload) {
          if (!isDevice(item)) {
            throw new Error('The device API returned an invalid device record.')
          }
          records.push(item)
        }

        if (!controller.signal.aborted) setDevices(records)
      } catch (loadError) {
        if (controller.signal.aborted) return
        setError(
          loadError instanceof Error
            ? loadError.message
            : 'An unexpected error occurred while loading devices.',
        )
      } finally {
        if (!controller.signal.aborted) setIsLoading(false)
      }
    }

    void loadDevices()
    return () => controller.abort()
  }, [search, status, deviceType, refresh, token])

  useEffect(() => {
    const controller = new AbortController()

    async function loadSummary() {
      setSummaryError(null)
      try {
        const payload = await apiRequest('/devices/summary', token, { signal: controller.signal })
        if (
          !isRecord(payload) ||
          typeof payload.total_devices !== 'number' ||
          typeof payload.online_count !== 'number' ||
          typeof payload.offline_count !== 'number'
        ) {
          throw new Error('The device API returned an invalid summary.')
        }
        if (!controller.signal.aborted) {
          setSummary({
            total_devices: payload.total_devices,
            online_count: payload.online_count,
            offline_count: payload.offline_count,
          })
        }
      } catch (loadError) {
        if (controller.signal.aborted) return
        setSummary(null)
        setSummaryError(loadError instanceof Error ? loadError.message : 'Unable to load the device summary.')
      }
    }

    void loadSummary()
    return () => controller.abort()
  }, [refresh, token])

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setFormError(null)
    const trimmedName = name.trim()
    const trimmedIp = ipAddress.trim()
    if (!trimmedName || trimmedName.length > 100) {
      setFormError('Enter a device name of 1 to 100 characters.')
      return
    }
    if (!isValidIPv4(trimmedIp)) {
      setFormError('Enter a valid IPv4 address.')
      return
    }
    const input: DeviceInput = {
      name: trimmedName,
      device_type: formType,
      ip_address: trimmedIp,
    }
    setSubmitting(true)
    try {
      const payload = await apiRequest('/devices', token, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(input),
      })
      if (!isDevice(payload)) throw new Error('The device API returned an invalid device record. Refresh the inventory before retrying.')
      setName('')
      setFormType('router')
      setIpAddress('')
      setShowForm(false)
      setSuccess(`${payload.name} was registered successfully.`)
      setRefresh((value) => value + 1)
    } catch (submitError) {
      setFormError(submitError instanceof Error ? submitError.message : 'Unable to register the device.')
    } finally {
      setSubmitting(false)
    }
  }

  const isAdmin = userRole === 'admin'

  return (
    <main className="dashboard">
      <header className="dashboard-header">
        <div className="brand-mark" aria-hidden="true">
          NP
        </div>
        <div>
          <h1>NetPulse</h1>
          <p>Network Monitoring Dashboard</p>
        </div>
        <div className="header-right">
          <span className="user-role">{userRole?.charAt(0).toUpperCase()}{userRole?.slice(1)}</span>
          {isAdmin && (
            <button className="primary-button add-button" type="button" onClick={() => {
              setName('')
              setFormType('router')
              setIpAddress('')
              setFormError(null)
              setSuccess(null)
              setShowForm(true)
            }} disabled={showForm}>
              + Add Device
            </button>
          )}
          <button className="secondary-button" type="button" onClick={onLogout}>Logout</button>
        </div>
      </header>

      {showForm && isAdmin && (
        <section className="registration-panel" aria-labelledby="registration-title">
          <h2 id="registration-title">Add Device</h2>
          <form onSubmit={handleSubmit}>
            <div className="form-fields">
              <label>Device name
                <input value={name} onChange={(event) => setName(event.target.value)} maxLength={100} required autoFocus />
              </label>
              <label>Device type
                <select value={formType} onChange={(event) => setFormType(event.target.value as DeviceType)}>
                  <option value="router">Router</option>
                  <option value="switch">Switch</option>
                  <option value="server">Server</option>
                </select>
              </label>
              <label>IP address
                <input value={ipAddress} onChange={(event) => setIpAddress(event.target.value)} placeholder="192.168.1.1" required />
              </label>
            </div>
            {formError && <p className="form-message error-message" role="alert">{formError}</p>}
            <div className="form-actions">
              <button className="primary-button" type="submit" disabled={submitting}>{submitting ? 'Adding…' : 'Add Device'}</button>
              <button className="secondary-button" type="button" disabled={submitting} onClick={() => setShowForm(false)}>Cancel</button>
            </div>
          </form>
        </section>
      )}
      {success && <p className="feedback-message" role="status">{success}</p>}
      {summaryError && <p className="feedback-message error-message" role="alert">Summary: {summaryError}</p>}

      <section className="summary-grid" aria-label="Device summary">
        <article className="summary-card total-card">
          <div className="summary-label">
            <h2>Total Devices</h2>
            <span className="summary-dot" aria-hidden="true" />
          </div>
          <p className="summary-value">{summary?.total_devices ?? '—'}</p>
        </article>
        <article className="summary-card online-card">
          <div className="summary-label">
            <h2>Online Devices</h2>
            <span className="summary-dot" aria-hidden="true" />
          </div>
          <p className="summary-value">{summary?.online_count ?? '—'}</p>
        </article>
        <article className="summary-card offline-card">
          <div className="summary-label">
            <h2>Offline Devices</h2>
            <span className="summary-dot" aria-hidden="true" />
          </div>
          <p className="summary-value">{summary?.offline_count ?? '—'}</p>
        </article>
      </section>

      <section className="analytics-panel" aria-labelledby="analytics-title">
        <div className="inventory-heading">
          <div><p className="eyebrow">Insights</p><h2 id="analytics-title">Device Analytics</h2></div>
        </div>
        {analyticsLoading ? <p className="state-message" role="status">Loading analytics…</p>
          : analyticsError ? <p className="state-message error-message" role="alert">{analyticsError}</p>
          : analytics && <div className="analytics-content">
            <div className="analytics-stats">
              <p><strong>{analytics.total_alerts}</strong> Total alerts</p>
              <p><strong>{analytics.repeated_alert_devices.length}</strong> Devices with repeated alerts</p>
            </div>
            <h3>Devices by type and status</h3>
            {analytics.by_type.length === 0 ? <p>No devices to display.</p> : analytics.by_type.map((group) => {
              const total = group.online + group.offline
              return <div className="analytics-row" key={group.device_type}>
                <span className="analytics-type">{group.device_type}</span>
                <div className="analytics-bar" role="img" aria-label={`${group.online} online, ${group.offline} offline`}>
                  <span className="bar-online" style={{ width: `${total ? group.online / total * 100 : 0}%` }} />
                  <span className="bar-offline" style={{ width: `${total ? group.offline / total * 100 : 0}%` }} />
                </div>
                <span>{group.online} online / {group.offline} offline</span>
              </div>
            })}
            <h3>Repeated alerts</h3>
            {analytics.repeated_alert_devices.length === 0 ? <p>No devices with repeated alerts.</p> :
              <div className="table-scroll"><table><thead><tr><th>Device</th><th>Alerts</th></tr></thead>
                <tbody>{analytics.repeated_alert_devices.map((device) =>
                  <tr key={device.device_id}><td>{device.name}</td><td>{device.alert_count}</td></tr>)}</tbody>
              </table></div>}
            <h3>Latest alert per device</h3>
            {analytics.latest_alerts.length === 0 ? <p>No alerts yet.</p> :
              <div className="alert-grid">{analytics.latest_alerts.map((alert) =>
                <article className="alert-card" key={alert.id}>
                  <strong>{alert.name}</strong><p>{alert.message}</p>
                  <time dateTime={alert.timestamp}>{new Date(alert.timestamp).toLocaleString()}</time>
                </article>)}</div>}
          </div>}
      </section>

      <section className="inventory-panel" aria-labelledby="inventory-title">
        <div className="inventory-heading">
          <div>
            <p className="eyebrow">Overview</p>
            <h2 id="inventory-title">Device Inventory</h2>
          </div>
          {!isLoading && !error && (
            <span className="device-count">
              {devices.length} {devices.length === 1 ? 'device' : 'devices'}
            </span>
          )}
        </div>

        <div className="filters">
          <label>Search
            <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search by device name" />
          </label>
          <label>Status
            <select value={status} onChange={(event) => setStatus(event.target.value)}>
              <option value="">All</option>
              <option value="online">Online</option>
              <option value="offline">Offline</option>
            </select>
          </label>
          <label>Device Type
            <select value={deviceType} onChange={(event) => setDeviceType(event.target.value)}>
              <option value="">All</option>
              <option value="router">Router</option>
              <option value="switch">Switch</option>
              <option value="server">Server</option>
            </select>
          </label>
          <button className="secondary-button" type="button" onClick={() => {
            setSearch('')
            setStatus('')
            setDeviceType('')
          }}>Clear Filters</button>
        </div>

        {isLoading ? (
          <p className="state-message" role="status">
            Loading devices…
          </p>
        ) : error ? (
          <p className="state-message error-message" role="alert">
            {error} Check that the FastAPI server is running.
          </p>
        ) : devices.length === 0 ? (
          <p className="state-message" role="status">
            {search.trim() || status || deviceType ? 'No devices match the selected filters.' : 'No devices found.'}
          </p>
        ) : (
          <div className="table-scroll">
            <table>
              <caption className="visually-hidden">NetPulse device inventory</caption>
              <thead>
                <tr>
                  <th scope="col">Device ID</th>
                  <th scope="col">Device Name</th>
                  <th scope="col">Device Type</th>
                  <th scope="col">IP Address</th>
                  <th scope="col">Status</th>
                </tr>
              </thead>
              <tbody>
                {devices.map((device) => (
                  <tr key={device.device_id}>
                    <td className="device-id">{device.device_id}</td>
                    <td className="device-name">{device.name}</td>
                    <td>
                      <span className="type-badge">{device.device_type}</span>
                    </td>
                    <td className="ip-address">{device.ip_address}</td>
                    <td>
                      <span className={`status-badge ${device.status}`}>
                        <span className="status-dot" aria-hidden="true" />
                        {device.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  )
}

export default App
