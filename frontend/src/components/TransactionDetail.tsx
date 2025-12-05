/**
 * Transaction Detail Component
 *
 * Shows detailed information for a selected transaction:
 * - Transaction details in a table
 * - Status change dropdown
 * - Real-time updates
 */

import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Transaction } from '../pages/DashboardPage'
import { apiPatch } from '../utils/api'
import '../styles/TransactionDetail.css'

interface TransactionDetailProps {
  transaction: Transaction
  token: string | null
  onBack: () => void
  onTransactionUpdated: (transaction: Transaction) => void
}

const STATUS_OPTIONS = ['sent', 'received', 'paid'] as const

export default function TransactionDetail({
  transaction,
  token,
  onBack,
  onTransactionUpdated
}: TransactionDetailProps) {
  const navigate = useNavigate()
  const [isUpdating, setIsUpdating] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // Format currency
  const formatCurrency = (amount: number): string => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(Math.abs(amount))
  }

  // Format date
  const formatDate = (dateString: string): string => {
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    })
  }

  // Get status color
  const getStatusColor = (status: string): string => {
    switch (status.toLowerCase()) {
      case 'sent':
        return '#ef4444'
      case 'received':
        return '#eab308'
      case 'paid':
        return '#22c55e'
      default:
        return '#6b7280'
    }
  }

  // Handle status change
  const handleStatusChange = async (newStatus: string) => {
    if (newStatus === transaction.status) return

    setIsUpdating(true)
    setError(null)

    try {
      const updatedTransaction = await apiPatch(
        `http://localhost:8000/api/transactions/${transaction.id}`,
        { status: newStatus },
        token
      )
      onTransactionUpdated(updatedTransaction)
    } catch (err) {
      // If session expired, apiPatch will handle redirect
      if (err instanceof Error && err.message === 'Session expired') {
        navigate('/')
        return
      }
      setError(err instanceof Error ? err.message : 'Error updating transaction')
    } finally {
      setIsUpdating(false)
    }
  }

  return (
    <div className="transaction-detail-container">
      <div className="detail-header">
        <button className="btn-back" onClick={onBack}>
          ← Back to List
        </button>
        <h2>Transaction Details #{transaction.id}</h2>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="detail-grid">
        <div className="detail-section">
          <h3>Details for transaction #{transaction.id}</h3>

          <div className="details-table">
            <div className="detail-row">
              <div className="detail-label">Date</div>
              <div className="detail-value">
                {formatDate(transaction.created_at)}
              </div>
            </div>

            <div className="detail-row">
              <div className="detail-label">To Contractor</div>
              <div className="detail-value">
                {transaction.to_contractor}
              </div>
            </div>

            <div className="detail-row">
              <div className="detail-label">Transaction Type</div>
              <div className="detail-value">
                {transaction.transaction_type}
              </div>
            </div>

            <div className="detail-row">
              <div className="detail-label">Amount</div>
              <div className="detail-value detail-amount">
                {formatCurrency(transaction.amount)}
              </div>
            </div>

            <div className="detail-row">
              <div className="detail-label">Current Status</div>
              <div className="detail-value">
                <span
                  className="status-badge"
                  style={{ backgroundColor: getStatusColor(transaction.status) }}
                >
                  {transaction.status.charAt(0).toUpperCase() +
                    transaction.status.slice(1)}
                </span>
              </div>
            </div>
          </div>
        </div>

        <div className="detail-section">
          <h3>Change Transaction State</h3>

          <div className="status-selector">
            <label htmlFor="status-select">New Status:</label>
            <select
              id="status-select"
              value={transaction.status}
              onChange={(e) => handleStatusChange(e.target.value)}
              disabled={isUpdating}
              className="status-select"
            >
              {STATUS_OPTIONS.map((status) => (
                <option key={status} value={status}>
                  {status.charAt(0).toUpperCase() + status.slice(1)}
                </option>
              ))}
            </select>

            {isUpdating && (
              <span className="updating-indicator">Updating...</span>
            )}
          </div>

          <div className="status-explanation">
            <h4>Status Guide:</h4>
            <ul>
              <li>
                <span
                  className="status-dot"
                  style={{ backgroundColor: '#ef4444' }}
                ></span>
                <strong>Sent:</strong> Transaction has been sent to beneficiary
              </li>
              <li>
                <span
                  className="status-dot"
                  style={{ backgroundColor: '#eab308' }}
                ></span>
                <strong>Received:</strong> Beneficiary has received the
                transaction
              </li>
              <li>
                <span
                  className="status-dot"
                  style={{ backgroundColor: '#22c55e' }}
                ></span>
                <strong>Paid:</strong> Payment has been completed
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
