/**
 * Transaction Form Component
 *
 * Allows users to create new transactions.
 * Features:
 * - Form validation
 * - Real-time validation feedback
 * - Loading state
 * - Error handling
 * - Contractor name suggestions
 */

import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { apiPost } from '../utils/api'
import '../styles/TransactionForm.css'

interface TransactionFormProps {
  token: string | null
  onTransactionCreated: (transaction: any) => void
  userBalance: number
}

interface FormData {
  to_contractor: string
  transaction_type: string
  amount: string
}

interface FormErrors {
  to_contractor?: string
  amount?: string
  general?: string
}

// Common contractors for suggestions
const SUGGESTED_CONTRACTORS = [
  'Amazon Online Store',
  'Georgia Power Electric Company',
  'The Tea Lounge',
  'Texaco',
  '7-Eleven',
  'H&M Online Store',
  'Jerry Hildreth',
  'Lawrence Pearson',
  'Whole Foods',
  'Southern Electric Company'
]

export default function TransactionForm({
  token,
  onTransactionCreated,
  userBalance = 0
}: TransactionFormProps) {
  const navigate = useNavigate()
  const [formData, setFormData] = useState<FormData>({
    to_contractor: '',
    transaction_type: 'Online Transfer',
    amount: ''
  })

  const [errors, setErrors] = useState<FormErrors>({})
  const [isLoading, setIsLoading] = useState(false)
  const [showSuggestions, setShowSuggestions] = useState(false)
  const contractorWrapperRef = useRef<HTMLDivElement | null>(null)

  // Validate form
  const validateForm = (): boolean => {
    const newErrors: FormErrors = {}

    if (!formData.to_contractor.trim()) {
      newErrors.to_contractor = 'Contractor name is required'
    }

    if (!formData.amount) {
      newErrors.amount = 'Amount is required'
    } else {
      const amount = parseFloat(formData.amount)
      if (isNaN(amount) || amount <= 0) {
        newErrors.amount = 'Amount must be greater than 0'
      }
      if (amount > userBalance) {
        newErrors.amount = 'Insufficient balance'
      }
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  // Handle form submission
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!validateForm()) return
    if (!token) return

    setIsLoading(true)
    setErrors({})

    try {
      const newTransaction = await apiPost(
        `http://localhost:8000/api/transactions/`,
        {
          to_contractor: formData.to_contractor,
          transaction_type: formData.transaction_type,
          amount: parseFloat(formData.amount)
        },
        token
      )
      onTransactionCreated(newTransaction)

      // Reset form
      setFormData({
        to_contractor: '',
        transaction_type: 'Online Transfer',
        amount: ''
      })
      setShowSuggestions(false)
    } catch (error) {
      // If session expired, apiPost will handle redirect
      if (error instanceof Error && error.message === 'Session expired') {
        navigate('/')
        return
      }
      setErrors({
        general: error instanceof Error ? error.message : 'Error creating transaction'
      })
    } finally {
      setIsLoading(false)
    }
  }

  // Filter suggestions based on input
  const filteredSuggestions = SUGGESTED_CONTRACTORS.filter(c =>
    c.toLowerCase().includes(formData.to_contractor.toLowerCase())
  )

  // Затваряне на предложенията при клик извън полето
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        contractorWrapperRef.current &&
        !contractorWrapperRef.current.contains(event.target as Node)
      ) {
        setShowSuggestions(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
    }
  }, [])

  return (
    <div className="transaction-form-container">
      <h2>Make a Transfer</h2>

      <form onSubmit={handleSubmit} className="transaction-form">
        {errors.general && (
          <div className="form-error">{errors.general}</div>
        )}

        <div className="form-group">
          <label>FROM ACCOUNT</label>
          <div className="account-info">
            Free Checking(4692) ${userBalance.toFixed(2)}
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="to_contractor">TO ACCOUNT</label>
          <div className="contractor-input-wrapper" ref={contractorWrapperRef}>
            <input
              id="to_contractor"
              type="text"
              placeholder="Search by typing..."
              value={formData.to_contractor}
              onChange={(e) => {
                setFormData({ ...formData, to_contractor: e.target.value })
                setShowSuggestions(true)
              }}
              onFocus={() => setShowSuggestions(true)}
              disabled={isLoading}
              className={errors.to_contractor ? 'error' : ''}
            />

            {showSuggestions && filteredSuggestions.length > 0 && (
              <div className="suggestions-dropdown">
                {filteredSuggestions.map((contractor) => (
                  <div
                    key={contractor}
                    className="suggestion-item"
                    onClick={() => {
                      setFormData({ ...formData, to_contractor: contractor })
                      setShowSuggestions(false)
                    }}
                  >
                    {contractor}
                  </div>
                ))}
              </div>
            )}
          </div>
          {errors.to_contractor && (
            <span className="field-error">{errors.to_contractor}</span>
          )}
        </div>

        <div className="form-group">
          <label htmlFor="transaction_type">TYPE</label>
          <select
            id="transaction_type"
            value={formData.transaction_type}
            onChange={(e) =>
              setFormData({ ...formData, transaction_type: e.target.value })
            }
            disabled={isLoading}
          >
            <option value="Online Transfer">Online Transfer</option>
            <option value="Card Payment">Card Payment</option>
            <option value="Wire Transfer">Wire Transfer</option>
            <option value="Cheque">Cheque</option>
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="amount">AMOUNT</label>
          <input
            id="amount"
            type="number"
            step="0.01"
            placeholder="$0.00"
            value={formData.amount}
            onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
            disabled={isLoading}
            className={errors.amount ? 'error' : ''}
          />
          {errors.amount && (
            <span className="field-error">{errors.amount}</span>
          )}
        </div>

        <button
          type="submit"
          className="btn btn-primary btn-full"
          disabled={isLoading}
        >
          {isLoading ? 'Submitting...' : 'SUBMIT'}
        </button>
      </form>
    </div>
  )
}
