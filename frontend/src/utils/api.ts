/**
 * API Utility Functions
 *
 * Provides a wrapper around fetch that automatically handles:
 * - JWT token authentication
 * - 401 errors (token expired) - auto logout and redirect
 * - Error handling
 */

interface ApiOptions extends RequestInit {
  token?: string | null
  showError?: boolean
}

/**
 * Make an authenticated API request
 *
 * @param url - API endpoint URL
 * @param options - Fetch options including token
 * @returns Promise with response data
 * @throws Error if request fails (except 401 which triggers auto-logout)
 */
export async function apiRequest<T = any>(
  url: string,
  options: ApiOptions = {}
): Promise<T> {
  const { token, showError = true, headers = {}, ...fetchOptions } = options

  // Add Authorization header if token is provided
  const authHeaders: HeadersInit = token
    ? { Authorization: `Bearer ${token}`, ...headers }
    : headers

  try {
    const response = await fetch(url, {
      ...fetchOptions,
      headers: {
        'Content-Type': 'application/json',
        ...authHeaders,
      },
    })

    // Handle 401 Unauthorized - token expired or invalid
    if (response.status === 401) {
      // Clear auth data from localStorage
      localStorage.removeItem('auth_token')
      localStorage.removeItem('auth_user')

      // Show message to user
      if (showError) {
        // Show user-friendly message
        const message = 'Вашата сесия е изтекла. Моля, влезте отново.'

        // Try to show a more elegant notification if possible
        // For now, use alert but could be replaced with toast library
        alert(message)
      }

      // Use window.location for full page reload to ensure clean state
      // This ensures all components are reset
      window.location.href = '/'

      // Throw error to stop execution
      throw new Error('Session expired')
    }

    // Handle other errors
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }))
      throw new Error(errorData.detail || `Request failed with status ${response.status}`)
    }

    // Return parsed JSON response
    return await response.json()
  } catch (error) {
    // Re-throw if it's already our error
    if (error instanceof Error && error.message === 'Session expired') {
      throw error
    }

    // Handle network errors
    if (error instanceof TypeError && error.message.includes('fetch')) {
      throw new Error('Network error. Please check your connection.')
    }

    throw error
  }
}

/**
 * GET request helper
 */
export async function apiGet<T = any>(
  url: string,
  token?: string | null,
  options?: Omit<ApiOptions, 'method' | 'token'>
): Promise<T> {
  return apiRequest<T>(url, {
    ...options,
    method: 'GET',
    token,
  })
}

/**
 * POST request helper
 */
export async function apiPost<T = any>(
  url: string,
  data?: any,
  token?: string | null,
  options?: Omit<ApiOptions, 'method' | 'body' | 'token'>
): Promise<T> {
  return apiRequest<T>(url, {
    ...options,
    method: 'POST',
    body: data ? JSON.stringify(data) : undefined,
    token,
  })
}

/**
 * PATCH request helper
 */
export async function apiPatch<T = any>(
  url: string,
  data?: any,
  token?: string | null,
  options?: Omit<ApiOptions, 'method' | 'body' | 'token'>
): Promise<T> {
  return apiRequest<T>(url, {
    ...options,
    method: 'PATCH',
    body: data ? JSON.stringify(data) : undefined,
    token,
  })
}

/**
 * DELETE request helper
 */
export async function apiDelete<T = any>(
  url: string,
  token?: string | null,
  options?: Omit<ApiOptions, 'method' | 'token'>
): Promise<T> {
  return apiRequest<T>(url, {
    ...options,
    method: 'DELETE',
    token,
  })
}
