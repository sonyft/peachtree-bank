/**
 * Main Application Component
 *
 * This component handles:
 * - Routing between Login and Dashboard
 * - Authentication state management
 * - Global layout structure
 */

import React, { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import AdminPage from './pages/AdminPage'
import { apiPost } from './utils/api'
import './App.css'

interface AuthContext {
  token: string | null
  user: any | null
  isLoading: boolean
}

export const AuthContext = React.createContext<AuthContext & {
  login: (username: string, password: string) => Promise<void>
  logout: () => void
  updateUser: (nextUser: any | null) => void
}>({
  token: null,
  user: null,
  isLoading: true,
  login: async () => {},
  logout: () => {},
  updateUser: () => {}
})

function App() {
  const [token, setToken] = useState<string | null>(null)
  const [user, setUser] = useState<any | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  // Initialize auth state from localStorage on app load
  useEffect(() => {
    const savedToken = localStorage.getItem('auth_token')
    const savedUser = localStorage.getItem('auth_user')

    if (savedToken && savedUser) {
      setToken(savedToken)
      setUser(JSON.parse(savedUser))
    }

    setIsLoading(false)
  }, [])

  const login = async (username: string, password: string) => {
    try {
      const data = await apiPost<{
        access_token: string
        token_type: string
        user: any
      }>(
        'http://localhost:8000/api/auth/login',
        { username, password },
        null, // No token needed for login
        { showError: false } // Don't show error for login failures
      )

      setToken(data.access_token)
      setUser(data.user)

      // Persist to localStorage
      localStorage.setItem('auth_token', data.access_token)
      localStorage.setItem('auth_user', JSON.stringify(data.user))
    } catch (error) {
      console.error('Login error:', error)
      throw error
    }
  }

  const logout = () => {
    setToken(null)
    setUser(null)
    localStorage.removeItem('auth_token')
    localStorage.removeItem('auth_user')
  }

  const updateUser = (nextUser: any | null) => {
    setUser(nextUser)
    if (nextUser) {
      localStorage.setItem('auth_user', JSON.stringify(nextUser))
    } else {
      localStorage.removeItem('auth_user')
    }
  }

  if (isLoading) {
    return <div className="loading">Loading...</div>
  }

  return (
    <AuthContext.Provider value={{ token, user, isLoading, login, logout, updateUser }}>
      <Router>
        <Routes>
          <Route
            path="/"
            element={token ? <Navigate to="/dashboard" /> : <LoginPage />}
          />
          <Route
            path="/dashboard"
            element={token ? <DashboardPage /> : <Navigate to="/" />}
          />
          <Route
            path="/admin"
            element={
              token ? (
                <AdminPage />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route path="/details/:transactionId" element={token ? <DashboardPage /> : <Navigate to="/" />} />
        </Routes>
      </Router>
    </AuthContext.Provider>
  )
}

export default App
