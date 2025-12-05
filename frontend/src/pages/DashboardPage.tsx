/**
 * Dashboard Page Component
 *
 * Main application page with:
 * - Transaction form (left side)
 * - Transaction list with filters and sorting (right side)
 * - Detail view when clicking on a transaction
 * - Status management with color coding
 */

import { useState, useEffect, useContext } from 'react'
import { useSearchParams, useNavigate } from 'react-router-dom'
import { AuthContext } from '../App'
import TransactionForm from '../components/TransactionForm'
import TransactionList from '../components/TransactionList'
import TransactionDetail from '../components/TransactionDetail'
import Header from '../components/Header'
import { apiGet } from '../utils/api'
import '../styles/DashboardPage.css'

export interface Transaction {
  id: number
  to_contractor: string
  transaction_type: string
  amount: number
  status: 'sent' | 'received' | 'paid'
  created_at: string
  updated_at: string
}

interface PaginatedResponse {
  items: Transaction[]
  total: number
  page: number
  page_size: number
  total_pages: number
  has_next: boolean
  has_previous: boolean
}

export default function DashboardPage() {
  const [transactions, setTransactions] = useState<Transaction[]>([])
  const [selectedTransaction, setSelectedTransaction] = useState<Transaction | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [sortBy, setSortBy] = useState<'date' | 'contractor' | 'amount'>('date')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc')
  const [searchTerm, setSearchTerm] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const [pageSize] = useState(10)
  const [totalPages, setTotalPages] = useState(0)
  const [total, setTotal] = useState(0)

  const [searchParams, setSearchParams] = useSearchParams()
  const navigate = useNavigate()
  const { user, token, logout, updateUser } = useContext(AuthContext)

  // Load transactions on component mount
  useEffect(() => {
    if (token) {
      loadTransactions()
    }
  }, [token, sortBy, sortOrder, searchTerm, currentPage])

  // Load transaction details if transaction_id is в URL
  useEffect(() => {
    const transactionId = searchParams.get('transaction_id')

    if (transactionId && transactions.length > 0) {
      const transaction = transactions.find(
        (t) => t.id === parseInt(transactionId, 10),
      )
      if (transaction) {
        setSelectedTransaction(transaction)
        return
      }
    }

    // Ако няма валиден transaction_id в URL – връщаме се към списъка
    setSelectedTransaction(null)
  }, [searchParams, transactions])

  // Fetch transactions from API
  const loadTransactions = async () => {
    if (!token) return

    setIsLoading(true)
    setError(null)

    try {
      const params = new URLSearchParams({
        sort_by: sortBy,
        order: sortOrder,
        page: currentPage.toString(),
        page_size: pageSize.toString(),
        ...(searchTerm && { search: searchTerm })
      })

      const data = await apiGet<PaginatedResponse>(
        `http://localhost:8000/api/transactions/?${params}`,
        token
      )
      setTransactions(data.items)
      setTotalPages(data.total_pages)
      setTotal(data.total)
    } catch (err) {
      // If session expired, apiGet will handle redirect
      if (err instanceof Error && err.message === 'Session expired') {
        logout()
        navigate('/')
        return
      }
      setError(err instanceof Error ? err.message : 'Error loading transactions')
    } finally {
      setIsLoading(false)
    }
  }

  // Handle new transaction created
  const handleTransactionCreated = (newTransaction: Transaction) => {
    // Reload transactions to get updated pagination
    loadTransactions()

    // Обновяваме баланса на потребителя локално, за да се отрази веднага в UI
    if (user) {
      const nextUser = {
        ...user,
        balance: user.balance - Math.abs(newTransaction.amount),
      }
      updateUser(nextUser)
    }
    setError(null)
  }

  // Handle transaction status updated
  const handleTransactionUpdated = (updatedTransaction: Transaction) => {
    setTransactions(transactions.map(t =>
      t.id === updatedTransaction.id ? updatedTransaction : t
    ))
    setSelectedTransaction(updatedTransaction)
  }

  // Клик на ред в таблицата – селектираме транзакцията и
  // добавяме `transaction_id` в URL query параметрите
  const handleTransactionClick = (transaction: Transaction) => {
    setSelectedTransaction(transaction)
    setSearchParams({ transaction_id: transaction.id.toString() })
  }

  const handleBackFromDetails = () => {
    setSelectedTransaction(null)
    setSearchParams({})
  }

  // Handle logout
  const handleLogout = () => {
    logout()
  }

  return (
    <div className="dashboard-container">
      <Header user={user} onLogout={handleLogout} />

      <main className="dashboard-content">
        {/* Left Panel - Transaction Form */}
        <aside className="dashboard-sidebar">
          <TransactionForm
            token={token}
            onTransactionCreated={handleTransactionCreated}
            userBalance={user?.balance}
          />
        </aside>

        {/* Right Panel - Transactions List or Detail View */}
        <section className="dashboard-main">
          {error && <div className="error-banner">{error}</div>}

          {selectedTransaction ? (
            // Detail View
            <TransactionDetail
              transaction={selectedTransaction}
              token={token}
              onBack={handleBackFromDetails}
              onTransactionUpdated={handleTransactionUpdated}
            />
          ) : (
            // List View
            <TransactionList
              transactions={transactions}
              isLoading={isLoading}
              sortBy={sortBy}
              setSortBy={setSortBy}
              sortOrder={sortOrder}
              setSortOrder={setSortOrder}
              searchTerm={searchTerm}
              setSearchTerm={setSearchTerm}
              onTransactionClick={handleTransactionClick}
              currentPage={currentPage}
              totalPages={totalPages}
              total={total}
              onPageChange={setCurrentPage}
            />
          )}
        </section>
      </main>
    </div>
  )
}
