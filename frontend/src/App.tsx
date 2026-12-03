import { useEffect, useState } from 'react'
import './App.css'

type DeviceStatus = 'online' | 'offline'
type DeviceType = 'router' | 'switch' | 'server'

interface Device {
  device_id: string
  name: string
  device_type: DeviceType
  ip_address: string
  status: DeviceStatus
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null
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

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()

    async function loadDevices() {
      try {
        const response = await fetch('/devices', { signal: controller.signal })
        if (!response.ok) {
          throw new Error(`The device API returned HTTP ${response.status}.`)
        }

        const payload: unknown = await response.json()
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

        setDevices(records)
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
  }, [])

  const onlineCount = devices.filter((device) => device.status === 'online').length
  const offlineCount = devices.filter((device) => device.status === 'offline').length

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
      </header>

      <section className="summary-grid" aria-label="Device summary">
        <article className="summary-card total-card">
          <div className="summary-label">
            <h2>Total Devices</h2>
            <span className="summary-dot" aria-hidden="true" />
          </div>
          <p className="summary-value">{devices.length}</p>
        </article>
        <article className="summary-card online-card">
          <div className="summary-label">
            <h2>Online Devices</h2>
            <span className="summary-dot" aria-hidden="true" />
          </div>
          <p className="summary-value">{onlineCount}</p>
        </article>
        <article className="summary-card offline-card">
          <div className="summary-label">
            <h2>Offline Devices</h2>
            <span className="summary-dot" aria-hidden="true" />
          </div>
          <p className="summary-value">{offlineCount}</p>
        </article>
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
            No devices found.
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
