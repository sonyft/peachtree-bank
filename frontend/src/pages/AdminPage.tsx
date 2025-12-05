/**
 * Admin Dashboard Page
 *
 * Main admin page with sidebar navigation for:
 * - Users Management
 * - Audit Logs
 */

import { useState, useContext } from 'react'
import { Navigate } from 'react-router-dom'
import { AuthContext } from '../App'
import AdminSidebar from '../components/AdminSidebar'
import UsersManagement from '../components/UsersManagement'
import AuditLogs from '../components/AuditLogs'
import Header from '../components/Header'
import '../styles/AdminPage.css'

type AdminView = 'users' | 'logs'

export default function AdminPage() {
  const { user, token, logout } = useContext(AuthContext)
  const [activeView, setActiveView] = useState<AdminView>('users')

  // Redirect if not logged in
  if (!user) {
    return <Navigate to="/" replace />
  }

  // Check if user is admin (case-insensitive check)
  const isAdmin = user.role && (user.role === 'admin' || user.role.toLowerCase() === 'admin')
  console.log(isAdmin)

  if (!isAdmin) {
    return <Navigate to="/dashboard" replace />
  }

  const handleLogout = () => {
    logout()
  }

  return (
    <div className="admin-container">
      <Header user={user} onLogout={handleLogout} />

      <div className="admin-content">
        <AdminSidebar activeView={activeView} onViewChange={setActiveView} />

        <main className="admin-main">
          {activeView === 'users' && <UsersManagement token={token} />}
          {activeView === 'logs' && <AuditLogs token={token} />}
        </main>
      </div>
    </div>
  )
}
