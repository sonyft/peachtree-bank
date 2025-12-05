/**
 * Audit Logs Component
 *
 * Displays audit logs showing:
 * - Who performed what action
 * - When it was performed
 * - What resource was affected
 * - IP address and user agent
 */

import { useState, useEffect } from 'react'
import { apiGet } from '../utils/api'
import '../styles/AuditLogs.css'

interface AuditLog {
  id: number
  user_id: number
  action: string
  resource_type: string
  resource_id: number | null
  old_values: string | null
  new_values: string | null
  ip_address: string | null
  user_agent: string | null
  created_at: string
  user?: {
    username: string
    full_name: string
  }
}

interface PaginatedAuditLogsResponse {
  items: AuditLog[]
  total: number
  page: number
  page_size: number
  total_pages: number
  has_next: boolean
  has_previous: boolean
}

interface AuditLogsProps {
  token: string | null
}

export default function AuditLogs({ token }: AuditLogsProps) {
  const [logs, setLogs] = useState<AuditLog[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [currentPage, setCurrentPage] = useState(1)
  const [totalPages, setTotalPages] = useState(0)
  const [total, setTotal] = useState(0)
  const [filters, setFilters] = useState({
    action: '',
    resource_type: '',
    user_id: ''
  })

  useEffect(() => {
    if (token) {
      loadLogs()
    }
  }, [token, currentPage, filters])

  const loadLogs = async () => {
    if (!token) return

    setIsLoading(true)
    setError(null)

    try {
      const params = new URLSearchParams({
        page: currentPage.toString(),
        page_size: '20',
        ...(filters.action && { action: filters.action }),
        ...(filters.resource_type && { resource_type: filters.resource_type }),
        ...(filters.user_id && { user_id: filters.user_id })
      })

      const data = await apiGet<PaginatedAuditLogsResponse>(
        `http://localhost:8000/api/audit/?${params}`,
        token
      )

      setLogs(data.items)
      setTotalPages(data.total_pages)
      setTotal(data.total)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error loading audit logs')
    } finally {
      setIsLoading(false)
    }
  }

  const getActionColor = (action: string) => {
    switch (action.toLowerCase()) {
      case 'create':
        return '#22c55e'
      case 'update':
        return '#3b82f6'
      case 'delete':
        return '#ef4444'
      case 'login':
        return '#10b981'
      case 'logout':
        return '#6b7280'
      default:
        return '#8b5cf6'
    }
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const parseJson = (jsonString: string | null) => {
    if (!jsonString) return null
    try {
      return JSON.parse(jsonString)
    } catch {
      return null
    }
  }

  return (
    <div className="audit-logs">
      <h2>Audit Logs</h2>

      {error && <div className="error-banner">{error}</div>}

      <div className="filters">
        <div className="filter-group">
          <label>Action:</label>
          <select
            value={filters.action}
            onChange={(e) => {
              setFilters({ ...filters, action: e.target.value })
              setCurrentPage(1)
            }}
          >
            <option value="">All Actions</option>
            <option value="create">Create</option>
            <option value="update">Update</option>
            <option value="delete">Delete</option>
            <option value="login">Login</option>
            <option value="logout">Logout</option>
            <option value="view">View</option>
          </select>
        </div>
        <div className="filter-group">
          <label>Resource Type:</label>
          <select
            value={filters.resource_type}
            onChange={(e) => {
              setFilters({ ...filters, resource_type: e.target.value })
              setCurrentPage(1)
            }}
          >
            <option value="">All Resources</option>
            <option value="Transaction">Transaction</option>
            <option value="User">User</option>
          </select>
        </div>
        <div className="filter-group">
          <label>User ID:</label>
          <input
            type="number"
            placeholder="Filter by user ID"
            value={filters.user_id}
            onChange={(e) => {
              setFilters({ ...filters, user_id: e.target.value })
              setCurrentPage(1)
            }}
          />
        </div>
      </div>

      {isLoading ? (
        <div className="loading">Loading audit logs...</div>
      ) : logs.length === 0 ? (
        <div className="empty-state">No audit logs found</div>
      ) : (
        <>
          <div className="logs-table">
            <div className="table-header">
              <div className="col-date">Date & Time</div>
              <div className="col-user">User ID</div>
              <div className="col-action">Action</div>
              <div className="col-resource">Resource</div>
              <div className="col-details">Details</div>
              <div className="col-ip">IP Address</div>
            </div>
            <div className="table-body">
              {logs.map((log) => {
                const oldValues = parseJson(log.old_values)
                const newValues = parseJson(log.new_values)

                return (
                  <div key={log.id} className="table-row">
                    <div className="col-date">{formatDate(log.created_at)}</div>
                    <div className="col-user">#{log.user_id}</div>
                    <div className="col-action">
                      <span
                        className="action-badge"
                        style={{ backgroundColor: getActionColor(log.action) }}
                      >
                        {log.action.toUpperCase()}
                      </span>
                    </div>
                    <div className="col-resource">
                      {log.resource_type}
                      {log.resource_id && ` #${log.resource_id}`}
                    </div>
                    <div className="col-details">
                      {oldValues && (
                        <div className="change-detail">
                          <strong>Old:</strong> {JSON.stringify(oldValues)}
                        </div>
                      )}
                      {newValues && (
                        <div className="change-detail">
                          <strong>New:</strong> {JSON.stringify(newValues)}
                        </div>
                      )}
                    </div>
                    <div className="col-ip">{log.ip_address || 'N/A'}</div>
                  </div>
                )
              })}
            </div>
          </div>

          {totalPages > 1 && (
            <div className="pagination">
              <div className="pagination-info">
                Showing {((currentPage - 1) * 20) + 1} - {Math.min(currentPage * 20, total)} of {total}
              </div>
              <div className="pagination-controls">
                <button
                  className="pagination-btn"
                  onClick={() => setCurrentPage(currentPage - 1)}
                  disabled={currentPage === 1}
                >
                  Previous
                </button>
                <span className="pagination-page">
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  className="pagination-btn"
                  onClick={() => setCurrentPage(currentPage + 1)}
                  disabled={currentPage === totalPages}
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
