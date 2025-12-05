/**
 * Users Management Component
 *
 * Displays all users with ability to:
 * - View user list with pagination
 * - Change user roles
 * - Create new users
 */

import { useState, useEffect } from 'react'
import { apiGet, apiPost, apiPatch } from '../utils/api'
import '../styles/UsersManagement.css'

interface User {
  id: number
  username: string
  email: string
  full_name: string
  role: string
  balance: number
  created_at: string
}

interface PaginatedUsersResponse {
  items: User[]
  total: number
  page: number
  page_size: number
  total_pages: number
  has_next: boolean
  has_previous: boolean
}

interface UsersManagementProps {
  token: string | null
}

export default function UsersManagement({ token }: UsersManagementProps) {
  const [users, setUsers] = useState<User[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [currentPage, setCurrentPage] = useState(1)
  const [totalPages, setTotalPages] = useState(0)
  const [total, setTotal] = useState(0)
  const [searchTerm, setSearchTerm] = useState('')
  const [showCreateForm, setShowCreateForm] = useState(false)
  const [isCreating, setIsCreating] = useState(false)

  // Form state for creating new user
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    full_name: ''
  })

  useEffect(() => {
    if (token) {
      loadUsers()
    }
  }, [token, currentPage, searchTerm])

  const loadUsers = async () => {
    if (!token) return

    setIsLoading(true)
    setError(null)

    try {
      const params = new URLSearchParams({
        page: currentPage.toString(),
        page_size: '20',
        ...(searchTerm && { search: searchTerm })
      })

      const data = await apiGet<PaginatedUsersResponse>(
        `http://localhost:8000/api/admin/users?${params}`,
        token
      )

      setUsers(data.items)
      setTotalPages(data.total_pages)
      setTotal(data.total)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error loading users')
    } finally {
      setIsLoading(false)
    }
  }

  const handleRoleChange = async (userId: number, newRole: string) => {
    if (!token) return

    try {
      const updatedUser = await apiPatch<User>(
        `http://localhost:8000/api/admin/users/${userId}/role?role=${newRole}`,
        {},
        token
      )

      // Update user in list
      setUsers(users.map(u => u.id === userId ? updatedUser : u))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error updating user role')
    }
  }

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!token) return

    setIsCreating(true)
    setError(null)

    try {
      await apiPost<User>(
        'http://localhost:8000/api/admin/users',
        formData,
        token
      )

      // Reset form
      setFormData({ username: '', email: '', password: '', full_name: '' })
      setShowCreateForm(false)

      // Reload users
      loadUsers()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error creating user')
    } finally {
      setIsCreating(false)
    }
  }

  const getRoleColor = (role: string) => {
    switch (role) {
      case 'admin':
        return '#ef4444'
      case 'user':
        return '#3b82f6'
      case 'viewer':
        return '#10b981'
      default:
        return '#6b7280'
    }
  }

  return (
    <div className="users-management">
      <div className="users-header">
        <h2>Users Management</h2>
        <button
          className="btn btn-primary"
          onClick={() => setShowCreateForm(!showCreateForm)}
        >
          {showCreateForm ? 'Cancel' : '+ Add New User'}
        </button>
      </div>

      {error && <div className="error-banner">{error}</div>}

      {showCreateForm && (
        <div className="create-user-form">
          <h3>Create New User</h3>
          <form onSubmit={handleCreateUser}>
            <div className="form-group">
              <label>Username</label>
              <input
                type="text"
                value={formData.username}
                onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                required
                minLength={3}
              />
            </div>
            <div className="form-group">
              <label>Email</label>
              <input
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label>Full Name</label>
              <input
                type="text"
                value={formData.full_name}
                onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label>Password</label>
              <input
                type="password"
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                required
                minLength={6}
              />
            </div>
            <button type="submit" className="btn btn-primary" disabled={isCreating}>
              {isCreating ? 'Creating...' : 'Create User'}
            </button>
          </form>
        </div>
      )}

      <div className="users-search-bar">
        <input
          type="text"
          placeholder="Search by username or email..."
          value={searchTerm}
          onChange={(e) => {
            setSearchTerm(e.target.value)
            setCurrentPage(1)
          }}
          className="users-search-input"
        />
      </div>

      {isLoading ? (
        <div className="loading">Loading users...</div>
      ) : users.length === 0 ? (
        <div className="empty-state">No users found</div>
      ) : (
        <>
          <div className="users-table">
            <div className="users-table-header">
              <div className="users-col-username">Username</div>
              <div className="users-col-email">Email</div>
              <div className="users-col-name">Full Name</div>
              <div className="users-col-role">Role</div>
              <div className="users-col-balance">Balance</div>
              <div className="users-col-actions">Actions</div>
            </div>
            <div className="users-table-body">
              {users.map((user) => (
                <div key={user.id} className="users-table-row">
                  <div className="users-col-username">{user.username}</div>
                  <div className="users-col-email">{user.email}</div>
                  <div className="users-col-name">{user.full_name}</div>
                  <div className="users-col-role">
                    <select
                      value={user.role}
                      onChange={(e) => handleRoleChange(user.id, e.target.value)}
                      className="users-role-select"
                      style={{ borderColor: getRoleColor(user.role) }}
                    >
                      <option value="admin">Admin</option>
                      <option value="user">User</option>
                      <option value="viewer">Viewer</option>
                    </select>
                  </div>
                  <div className="users-col-balance">${user.balance.toFixed(2)}</div>
                  <div className="users-col-actions">
                    <span
                      className="role-badge"
                      style={{ backgroundColor: getRoleColor(user.role) }}
                    >
                      {user.role.toUpperCase()}
                    </span>
                  </div>
                </div>
              ))}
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
