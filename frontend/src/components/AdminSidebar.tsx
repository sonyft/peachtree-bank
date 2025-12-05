/**
 * Admin Sidebar Component
 *
 * Navigation sidebar for admin panel
 */

import '../styles/AdminSidebar.css'

type AdminView = 'users' | 'logs'

interface AdminSidebarProps {
  activeView: AdminView
  onViewChange: (view: AdminView) => void
}

export default function AdminSidebar({ activeView, onViewChange }: AdminSidebarProps) {
  return (
    <aside className="admin-sidebar">
      <h2>Admin Panel</h2>
      <nav className="admin-nav">
        <button
          className={`nav-item ${activeView === 'users' ? 'active' : ''}`}
          onClick={() => onViewChange('users')}
        >
          <span className="nav-icon">👥</span>
          <span className="nav-label">Users Management</span>
        </button>
        <button
          className={`nav-item ${activeView === 'logs' ? 'active' : ''}`}
          onClick={() => onViewChange('logs')}
        >
          <span className="nav-icon">📋</span>
          <span className="nav-label">Audit Logs</span>
        </button>
      </nav>
    </aside>
  )
}
