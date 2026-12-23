
import { useEffect, useState } from 'react'
import './App.css'

const API_BASE = 'http://127.0.0.1:8000'

function App() {
  const [apis, setApis] = useState([])
  const [statistics, setStatistics] = useState([])
  const [incidents, setIncidents] = useState([])
  const [results, setResults] = useState([])
  const [selectedApi, setSelectedApi] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // New API registration states
  const [newApiUrl, setNewApiUrl] = useState('')
  const [addingApi, setAddingApi] = useState(false)

  useEffect(() => {
    fetchDashboardData()

    const interval = setInterval(fetchDashboardData, 10000)

    return () => clearInterval(interval)
  }, [])

  // Fetch dashboard data
  async function fetchDashboardData() {
    try {
      setError('')

      const endpoints = [
        '/apis',
        '/statistics',
        '/incidents',
        '/results?limit=50'
      ]

      const responses = await Promise.all(
        endpoints.map(async (endpoint) => {
          try {
            const response = await fetch(`${API_BASE}${endpoint}`)

            if (!response.ok) {
              throw new Error(`HTTP ${response.status}`)
            }

            return await response.json()
          } catch (err) {
            throw new Error(`${endpoint}: ${err.message}`)
          }
        })
      )

      const [
        apisData,
        statsData,
        incidentsData,
        resultsData
      ] = responses

      // Extract data from backend responses

const apiList = Array.isArray(apisData)
  ? apisData
  : apisData.apis || []

const statsList = Array.isArray(statsData)
  ? statsData
  : statsData.statistics || []

const incidentList = Array.isArray(incidentsData)
  ? incidentsData
  : incidentsData.incidents || []

const resultList = Array.isArray(resultsData)
  ? resultsData
  : resultsData.results || []


      // Store the latest result for each API
      const latestResults = {}

      resultList.forEach((item) => {
        const url = Array.isArray(item) ? item[1] : item.url

        if (url && !latestResults[url]) {
          latestResults[url] = item
        }
      })

      // Format API information
      const formattedApis = apiList.map((item) => {
        const url = item.url
        const isActive = Boolean(item.is_active)

        const result = latestResults[url]

        return {
          id: item.id,
          url,
          is_active: isActive,

          status: !isActive
            ? 'PAUSED'
            : result
              ? Array.isArray(result)
                ? result[2]
                : result.status
              : 'UNKNOWN',

          statusCode: isActive && result
            ? Array.isArray(result)
              ? result[3]
              : result.status_code
            : null,

          responseTime: isActive && result
            ? Array.isArray(result)
              ? result[4]
              : result.response_time
            : null
        }
      })

      setApis(formattedApis)
      setStatistics(statsList)
      setIncidents(incidentList)
      setResults(resultList)

      // Keep the selected API if it still exists
      setSelectedApi((current) =>
        current && formattedApis.some((api) => api.url === current)
          ? current
          : formattedApis[0]?.url || ''
      )

    } catch (err) {
      console.error('Dashboard fetch error:', err)
      setError(`Unable to load dashboard data. ${err.message}`)
    } finally {
      setLoading(false)
    }
  }

  // Add a new API
  async function addApi(event) {
    event.preventDefault()

    if (!newApiUrl.trim()) {
      setError('Please enter an API URL.')
      return
    }

    try {
      setAddingApi(true)
      setError('')

      const response = await fetch(`${API_BASE}/apis`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          url: newApiUrl.trim()
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not add API.')
      }

      setNewApiUrl('')

      await fetchDashboardData()

      alert(data.message || 'API added successfully.')

    } catch (err) {
      setError(err.message)
    } finally {
      setAddingApi(false)
    }
  }

  // Activate or deactivate an API
  async function toggleApiStatus(api) {
    try {
      setError('')

      const response = await fetch(`${API_BASE}/apis/status`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          url: api.url,
          is_active: !api.is_active
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not update API status.')
      }

      await fetchDashboardData()

    } catch (err) {
      setError(err.message)
    }
  }

  // Delete an API
  async function deleteApi(url) {
    const confirmed = window.confirm(
      `Are you sure you want to delete ${url}?`
    )

    if (!confirmed) return

    try {
      setError('')

      const response = await fetch(
        `${API_BASE}/apis?url=${encodeURIComponent(url)}`,
        {
          method: 'DELETE'
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not delete API.')
      }

      if (selectedApi === url) {
        setSelectedApi('')
      }

      await fetchDashboardData()

      alert(data.message || 'API deleted successfully.')

    } catch (err) {
      setError(err.message)
    }
  }

  // Dashboard statistics

  const totalChecks = statistics.reduce(
    (sum, item) => sum + (Number(item.total_checks) || 0),
    0
  )

  const totalUp = apis.filter(
    (api) => api.is_active && api.status === 'UP'
  ).length

  const totalDown = apis.filter(
    (api) => api.is_active && api.status === 'DOWN'
  ).length

  const averageUptime =
    statistics.length > 0
      ? statistics.reduce(
          (sum, item) => sum + (Number(item.uptime) || 0),
          0
        ) / statistics.length
      : 0

  const responseTimes = statistics
    .map((item) => item.average_response_time)
    .filter(
      (value) => value !== null && value !== undefined
    )
    .map(Number)
    .filter(Number.isFinite)

  const averageResponseTime =
    responseTimes.length > 0
      ? responseTimes.reduce((sum, value) => sum + value, 0) /
        responseTimes.length
      : 0

  // Response time chart data

  const chartValues = results
    .filter((item) => {
      const url = Array.isArray(item) ? item[1] : item.url
      return url === selectedApi
    })
    .slice(0, 20)
    .reverse()
    .map((item) => {
      const responseTime = Array.isArray(item)
        ? item[4]
        : item.response_time

      return responseTime === null || responseTime === undefined
        ? null
        : Number(responseTime)
    })
    .filter(
      (value) => value !== null && Number.isFinite(value)
    )

  const chartMax = Math.max(...chartValues, 1)

  const chartPoints = chartValues
    .map((value, index) => {
      const x =
        chartValues.length > 1
          ? 40 + (index * 620) / (chartValues.length - 1)
          : 350

      const y = 190 - (value / chartMax) * 150

      return `${x},${y}`
    })
    .join(' ')

  // Date formatting

  function formatDate(value) {
    if (!value) return 'Not resolved'

    const date = new Date(value)

    if (Number.isNaN(date.getTime())) {
      return value
    }

    return date.toLocaleString()
  }

  return (
    <div className="dashboard">

      {/* Header */}

      <header className="topbar">
        <div>
          <h1>API Sentinel</h1>
          <p>API Monitoring & Incident Management</p>
        </div>

        <div className="connection-status">
          <span className="live-dot"></span>
          Live Monitoring
        </div>
      </header>

      <main className="main-content">

        {/* Dashboard heading */}

        <section className="welcome-section">
          <div>
            <h2>Dashboard Overview</h2>
            <p>Monitor your APIs and track service health.</p>
          </div>

          <button onClick={fetchDashboardData}>
            Refresh Data
          </button>
        </section>

        {error && (
          <p className="error-message">{error}</p>
        )}

        {loading ? (
          <p className="loading-message">
            Loading dashboard data...
          </p>
        ) : (
          <>

            {/* Statistics cards */}

            <section className="stats-grid">

              <div className="stat-card">
                <p>Total APIs</p>
                <h2>{apis.length}</h2>
                <span>Monitored endpoints</span>
              </div>

              <div className="stat-card">
                <p>APIs Online</p>
                <h2 className="success-text">{totalUp}</h2>
                <span>Currently operational</span>
              </div>

              <div className="stat-card">
                <p>APIs Down</p>
                <h2 className="danger-text">{totalDown}</h2>
                <span>Require attention</span>
              </div>

              <div className="stat-card">
                <p>Average Uptime</p>
                <h2>{averageUptime.toFixed(2)}%</h2>
                <span>Based on recorded checks</span>
              </div>

              <div className="stat-card">
                <p>Average Response</p>
                <h2>{averageResponseTime.toFixed(2)} ms</h2>
                <span>Successful checks</span>
              </div>

              <div className="stat-card">
                <p>Total Checks</p>
                <h2>{totalChecks}</h2>
                <span>Recorded monitoring checks</span>
              </div>

            </section>

            {/* Response time chart */}

            <section className="panel chart-panel">

              <div className="panel-heading">
                <div>
                  <h2>Response Time Trend</h2>
                  <p>
                    Latest response-time measurements for the selected API
                  </p>
                </div>

                <select
                  value={selectedApi}
                  onChange={(event) => setSelectedApi(event.target.value)}
                >
                  <option value="">Select API</option>

                  {apis.map((api) => (
                    <option key={api.url} value={api.url}>
                      {api.url}
                    </option>
                  ))}
                </select>
              </div>

              {chartValues.length > 0 ? (
                <>

                  <div className="chart-summary">
                    <span>Latest response time</span>

                    <strong>
                      {chartValues[chartValues.length - 1].toFixed(2)} ms
                    </strong>
                  </div>

                  <div className="chart-container">

                    <svg
                      viewBox="0 0 700 240"
                      preserveAspectRatio="none"
                      className="response-chart"
                    >

                      {[40, 90, 140, 190].map((y) => (
                        <line
                          key={y}
                          x1="40"
                          y1={y}
                          x2="660"
                          y2={y}
                          className="chart-grid"
                        />
                      ))}

                      <polyline
                        points={chartPoints}
                        className="chart-line"
                      />

                      {chartValues.map((value, index) => {
                        const x =
                          chartValues.length > 1
                            ? 40 + (index * 620) / (chartValues.length - 1)
                            : 350

                        const y = 190 - (value / chartMax) * 150

                        return (
                          <circle
                            key={index}
                            cx={x}
                            cy={y}
                            r="4"
                            className="chart-point"
                          />
                        )
                      })}

                    </svg>

                  </div>

                  <div className="chart-labels">
                    <span>Older checks</span>
                    <span>Recent checks</span>
                  </div>

                </>
              ) : (
                <p className="loading-message">
                  No response-time data available for this API yet.
                </p>
              )}

            </section>

            {/* Add New API */}

            <section className="panel">
              <div className="panel-heading">
                <div>
                  <h2>Add New API</h2>
                  <p>Register an endpoint for monitoring</p>
                </div>
              </div>

              <form onSubmit={addApi} className="add-api-form">
                <input
                  type="url"
                  placeholder="Enter API URL (https://example.com)"
                  value={newApiUrl}
                  onChange={(event) => setNewApiUrl(event.target.value)}
                  required
                />

                <button type="submit" disabled={addingApi}>
                  {addingApi ? 'Adding...' : 'Add API'}
                </button>
              </form>
            </section>

            {/* Monitored APIs */}

            <section className="panel">

              <div className="panel-heading">
                <div>
                  <h2>Monitored APIs</h2>
                  <p>Current status of your endpoints</p>
                </div>
              </div>

              <div className="table-container">

                <table>
                  <thead>
                    <tr>
                      <th>API Endpoint</th>
                      <th>Status</th>
                      <th>HTTP Code</th>
                      <th>Response Time</th>
                      <th>Actions</th>
                    </tr>
                  </thead>

                  <tbody>
                    {apis.length === 0 ? (
                      <tr>
                        <td colSpan="5">
                          No API endpoints found.
                        </td>
                      </tr>
                    ) : (
                      apis.map((api) => (
                        <tr key={api.url}>
                          <td>{api.url}</td>

                          <td>
                            <span
                              className={`status-badge ${(api.status || 'unknown').toLowerCase()}`}
                            >
                              {api.status}
                            </span>
                          </td>

                          <td>{api.statusCode ?? '-'}</td>

                          <td>
                            {api.responseTime !== null &&
                            api.responseTime !== undefined
                              ? `${Number(api.responseTime).toFixed(2)} ms`
                              : '-'}
                          </td>

                          <td>
                            <div
                              style={{
                                display: 'flex',
                                gap: '8px',
                                flexWrap: 'wrap'
                              }}
                            >
                              <button
                                onClick={() => toggleApiStatus(api)}
                                style={{
                                  padding: '7px 12px',
                                  border: 'none',
                                  borderRadius: '6px',
                                  cursor: 'pointer',
                                  background: api.is_active
                                    ? '#d97706'
                                    : '#16a34a',
                                  color: 'white'
                                }}
                              >
                                {api.is_active ? 'Deactivate' : 'Activate'}
                              </button>

                              <button
                                onClick={() => deleteApi(api.url)}
                                style={{
                                  padding: '7px 12px',
                                  border: 'none',
                                  borderRadius: '6px',
                                  cursor: 'pointer',
                                  background: '#dc2626',
                                  color: 'white'
                                }}
                              >
                                Delete
                              </button>
                            </div>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>

              </div>

            </section>

            {/* Incident History */}

            <section className="panel">

              <div className="panel-heading">
                <div>
                  <h2>Incident History</h2>
                  <p>Service failures and recovery records</p>
                </div>

                <span>{incidents.length} incidents</span>
              </div>

              <div className="table-container">

                <table>
                  <thead>
                    <tr>
                      <th>API Endpoint</th>
                      <th>Started At</th>
                      <th>Resolved At</th>
                      <th>Duration</th>
                      <th>Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    {incidents.length === 0 ? (
                      <tr>
                        <td colSpan="5">
                          No incidents recorded.
                        </td>
                      </tr>
                    ) : (
                      incidents.map((incident, index) => {
                        const values = Array.isArray(incident)
                          ? {
                              id: incident[0],
                              url: incident[1],
                              startedAt: incident[2],
                              resolvedAt: incident[3],
                              duration: incident[4],
                              status: incident[5]
                            }
                          : {
                              id: incident.id,
                              url: incident.url,
                              startedAt: incident.started_at,
                              resolvedAt: incident.resolved_at,
                              duration: incident.duration,
                              status: incident.status
                            }

                        return (
                          <tr key={values.id || index}>
                            <td>{values.url}</td>

                            <td>
                              {formatDate(values.startedAt)}
                            </td>

                            <td>
                              {formatDate(values.resolvedAt)}
                            </td>

                            <td>
                              {values.duration !== null &&
                              values.duration !== undefined
                                ? `${Number(values.duration).toFixed(2)} sec`
                                : '-'}
                            </td>

                            <td>
                              <span
                                className={`status-badge ${(values.status || 'unknown').toLowerCase()}`}
                              >
                                {values.status || 'UNKNOWN'}
                              </span>
                            </td>
                          </tr>
                        )
                      })
                    )}
                  </tbody>
                </table>

              </div>

            </section>

          </>
        )}

      </main>
    </div>
  )
}

export default App
