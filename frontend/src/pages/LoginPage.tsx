/**
 * Login Page Component
 * 
 * Handles user authentication with username and password.
 * Features:
 * - Form validation
 * - Error handling
 * - Loading state
 * - Responsive design
 */

import { useState, useContext } from 'react'
import { useNavigate } from 'react-router-dom'
import { AuthContext } from '../App'
import '../styles/LoginPage.css'

interface FormErrors {
  username?: string
  password?: string
  general?: string
}

export default function LoginPage() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [errors, setErrors] = useState<FormErrors>({})

  const navigate = useNavigate()
  const { login } = useContext(AuthContext)

  // Validate form inputs
  const validateForm = (): boolean => {
    const newErrors: FormErrors = {}

    if (!username.trim()) {
      newErrors.username = 'Username is required'
    }

    if (!password) {
      newErrors.password = 'Password is required'
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  // Handle login form submission
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!validateForm()) return

    setIsLoading(true)
    setErrors({})

    try {
      await login(username, password)
      navigate('/dashboard')
    } catch (error) {
      setErrors({
        general: 'Invalid username or password'
      })
    } finally {
      setIsLoading(false)
    }
  }

  // Demo login for testing
  const handleDemoLogin = async () => {
    setUsername('demo')
    setPassword('demo123')
    setIsLoading(true)

    try {
      await login('demo', 'demo123')
      navigate('/dashboard')
    } catch {
      setErrors({
        general: 'Demo account not available. Use test credentials.'
      })
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <h1>Peachtree Bank</h1>
          <p>Transaction Management System</p>
        </div>

        <form onSubmit={handleSubmit} className="login-form">
          {errors.general && (
            <div className="error-message">{errors.general}</div>
          )}

          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              placeholder="Enter your username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              disabled={isLoading}
              className={errors.username ? 'error' : ''}
            />
            {errors.username && (
              <span className="field-error">{errors.username}</span>
            )}
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              disabled={isLoading}
              className={errors.password ? 'error' : ''}
            />
            {errors.password && (
              <span className="field-error">{errors.password}</span>
            )}
          </div>

          <button
            type="submit"
            className="btn btn-primary btn-full"
            disabled={isLoading}
          >
            {isLoading ? 'Logging in...' : 'Login'}
          </button>
        </form>

        <div className="divider">
          <span>Demo Credentials</span>
        </div>

        <div className="demo-info">
          <p><strong>Username:</strong> demo</p>
          <p><strong>Password:</strong> demo123</p>
          <button
            type="button"
            className="btn btn-secondary btn-full"
            onClick={handleDemoLogin}
            disabled={isLoading}
          >
            Use Demo Account
          </button>
        </div>
      </div>
    </div>
  )
}
