/**
 * Transaction List Component
 *
 * Displays transactions with:
 * - Sorting by date, contractor, or amount
 * - Search functionality
 * - Status color coding
 * - Click to view details
 */

import { Transaction } from '../pages/DashboardPage'
import '../styles/TransactionList.css'

interface TransactionListProps {
  transactions: Transaction[]
  isLoading: boolean
  sortBy: 'date' | 'contractor' | 'amount'
  setSortBy: (sort: 'date' | 'contractor' | 'amount') => void
  sortOrder: 'asc' | 'desc'
  setSortOrder: (order: 'asc' | 'desc') => void
  searchTerm: string
  setSearchTerm: (search: string) => void
  onTransactionClick: (transaction: Transaction) => void
  currentPage: number
  totalPages: number
  total: number
  onPageChange: (page: number) => void
}

// Get color based on transaction status
const getStatusColor = (status: string): string => {
  switch (status.toLowerCase()) {
    case 'sent':
      return '#ef4444' // red
    case 'received':
      return '#eab308' // yellow
    case 'paid':
      return '#22c55e' // green
    default:
      return '#6b7280' // gray
  }
}

export default function TransactionList({
  transactions,
  isLoading,
  sortBy,
  setSortBy,
  sortOrder,
  setSortOrder,
  searchTerm,
  setSearchTerm,
  onTransactionClick,
  currentPage,
  totalPages,
  total,
  onPageChange
}: TransactionListProps) {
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
    const now = new Date()
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
    const yesterday = new Date(today)
    yesterday.setDate(yesterday.getDate() - 1)
    const txDate = new Date(date.getFullYear(), date.getMonth(), date.getDate())

    if (txDate.getTime() === today.getTime()) return 'Today'
    if (txDate.getTime() === yesterday.getTime()) return 'Yesterday'

    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric'
    })
  }

  // Handle sort toggle
  const toggleSort = (newSort: 'date' | 'contractor' | 'amount') => {
    if (sortBy === newSort) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')
    } else {
      setSortBy(newSort)
      setSortOrder('desc')
    }
  }

  return (
    <div className="transaction-list-container">
      <h2>Recent Transactions</h2>

      {/* Search Bar */}
      <div className="transactions-search-bar">
        <input
          type="text"
          placeholder="Search by contractor..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="transactions-search-input"
        />

        {/* Sort Controls */}
        <div className="sort-controls">
          <span className="sort-label">Sort by:</span>
          <button
            className={`sort-btn ${sortBy === 'date' ? 'active' : ''}`}
            onClick={() => toggleSort('date')}
          >
            DATE {sortBy === 'date' && (sortOrder === 'asc' ? '▲' : '▼')}
          </button>
          <button
            className={`sort-btn ${sortBy === 'contractor' ? 'active' : ''}`}
            onClick={() => toggleSort('contractor')}
          >
            BENEFICIARY {sortBy === 'contractor' && (sortOrder === 'asc' ? '▲' : '▼')}
          </button>
          <button
            className={`sort-btn ${sortBy === 'amount' ? 'active' : ''}`}
            onClick={() => toggleSort('amount')}
          >
            AMOUNT {sortBy === 'amount' && (sortOrder === 'asc' ? '▲' : '▼')}
          </button>
        </div>
      </div>



      {/* Transactions Table */}
      {isLoading ? (
        <div className="loading">Loading transactions...</div>
      ) : transactions.length === 0 ? (
        <div className="empty-state">
          <p>No transactions found</p>
        </div>
      ) : (
        <div className="transactions-table">
          <div className="transactions-table-header">
            <div className="transactions-col-date">Date</div>
            <div className="transactions-col-beneficiary">Beneficiary</div>
            <div className="transactions-col-type">Type</div>
            <div className="transactions-col-amount">Amount</div>
            <div className="transactions-col-status">Status</div>
          </div>

          <div className="transactions-table-body">
            {transactions.map((transaction) => (
              <div
                key={transaction.id}
                className="transactions-table-row"
                onClick={() => onTransactionClick(transaction)}
                role="button"
                tabIndex={0}
              >
                <div className="transactions-col-date">
                  {formatDate(transaction.created_at)}
                </div>
                <div className="transactions-col-beneficiary">
                  {transaction.to_contractor}
                </div>
                <div className="transactions-col-type">
                  {transaction.transaction_type}
                </div>
                <div className="transactions-col-amount">
                  {formatCurrency(transaction.amount)}
                </div>
                <div className="transactions-col-status">
                  <span
                    className="status-badge"
                    style={{ backgroundColor: getStatusColor(transaction.status) }}
                  >
                    {transaction.status.charAt(0).toUpperCase() + transaction.status.slice(1)}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Pagination Controls */}
      {!isLoading && totalPages > 1 && (
        <div className="pagination">
          <div className="pagination-info">
            Showing {((currentPage - 1) * 10) + 1} - {Math.min(currentPage * 10, total)} of {total}
          </div>
          <div className="pagination-controls">
            <button
              className="pagination-btn"
              onClick={() => onPageChange(currentPage - 1)}
              disabled={currentPage === 1}
            >
              Previous
            </button>
            <span className="pagination-page">
              Page {currentPage} of {totalPages}
            </span>
            <button
              className="pagination-btn"
              onClick={() => onPageChange(currentPage + 1)}
              disabled={currentPage === totalPages}
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
