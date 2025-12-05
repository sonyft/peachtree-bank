/**
 * Application Header Component
 *
 * Displays:
 * - Application title
 * - User information
 * - Logout button
 * - (Dev only) Reset balance button for testing
 */

import { useContext, useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { AuthContext } from '../App'
import { apiPost } from '../utils/api'
import '../styles/Header.css'

interface HeaderProps {
  user: any
  onLogout: () => void
}

export default function Header({ user, onLogout }: HeaderProps) {
  const navigate = useNavigate()
  const location = useLocation()
  const { updateUser, token } = useContext(AuthContext)
  const [isResetting, setIsResetting] = useState(false)
  const isAdminPage = location.pathname === '/admin'

  const handleLogout = () => {
    onLogout()
    navigate('/')
  }

  const handleResetBalance = async () => {
    if (!user || !token || import.meta.env.MODE !== 'development' || isResetting) return

    try {
      setIsResetting(true)
      const updatedUser = await apiPost(
        `http://localhost:8000/api/auth/reset-balance`,
        undefined,
        token,
        { showError: false }
      )
      updateUser(updatedUser)
    } catch (e) {
      // If session expired, apiPost will handle redirect
      if (e instanceof Error && e.message === 'Session expired') {
        return
      }
      // Handle other errors silently for reset balance
      console.error('Error resetting balance', e)
    } finally {
      setIsResetting(false)
    }
  }

  return (
    <header className="header">
      <div className="header-content">
        <div className="header-left">
          <h1 className="app-title">Peachtree Bank</h1>
          <span className="app-subtitle">Transaction Management</span>
        </div>

        <div className="header-right">
          {user && (
            <>
              <div className="user-info">
                <span className="user-name">{user.full_name}</span>
                <span className="user-account">{user.from_account}</span>
                <span className="user-balance">
                  ${user.balance.toFixed(2)}
                  {import.meta.env.MODE === 'development' && user.username === 'demo' && (
                    <button
                      type="button"
                      className="reset-balance-btn"
                      title="Reset balance to $50,000 (test only, remove in production)"
                      onClick={handleResetBalance}
                      disabled={isResetting}
                    >
                      ⟳
                    </button>
                  )}
                </span>
              </div>
              {user && (user.role === 'admin' || (user.role && user.role.toLowerCase() === 'admin')) && (
                <button
                  className="btn btn-primary btn-small"
                  onClick={() => navigate(isAdminPage ? '/dashboard' : '/admin')}
                  title={isAdminPage ? 'Go to Dashboard - View transactions' : 'Admin Panel - Manage users and view audit logs'}
                >
                  {isAdminPage ? '📊 Dashboard' : '⚙️ Admin'}
                </button>
              )}
              <button
                className="btn btn-outline btn-small"
                onClick={handleLogout}
              >
                Logout
              </button>
            </>
          )}
        </div>
      </div>
    </header>
  )
}
