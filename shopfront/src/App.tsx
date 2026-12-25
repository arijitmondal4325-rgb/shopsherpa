import { useEffect, useState } from 'react'
import './App.css'

type UserRole = 'buyer' | 'merchant'

interface User {
  isLoggedIn: boolean
  role: UserRole | ''
  name: string
  accessToken?: string
}

interface AuthResponse {
  access_token?: string
  user?: {
    id?: string
    role?: UserRole
    full_name?: string
  }
  detail?: unknown
  message?: unknown
}

interface ApiResponse extends AuthResponse {
  id?: string
  email?: string
  full_name?: string
  role?: UserRole
  organization?: {
    id: string
    name: string
  }
  is_active?: boolean
}

function getErrorMessage(data: AuthResponse, fallback: string): string {
  if (typeof data.detail === 'string') {
    return data.detail
  }

  if (typeof data.message === 'string') {
    return data.message
  }

  if (data.detail || data.message) {
    return JSON.stringify(data.detail || data.message)
  }

  return fallback
}

async function readResponse(response: Response): Promise<ApiResponse> {
  const text = await response.text()

  if (!text) {
    return {}
  }

  try {
    return JSON.parse(text) as ApiResponse
  } catch {
    throw new Error(
      `Server returned an unexpected response (${response.status}).`
    )
  }
}

function App() {
  const [showAuth, setShowAuth] = useState<'login' | 'register'>('login')
  const [user, setUser] = useState<User>({
    isLoggedIn: false,
    role: '',
    name: '',
    accessToken: window.localStorage.getItem('shopsherpa_access_token') || '',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [organization_name, setOrganization_name] = useState<string>('')

  const normalizeRole = (backendRole: string | undefined): UserRole => {
    if (backendRole === 'merchant') return 'merchant'
    return 'buyer'
  }

  // Check whether the user is already logged in.
  useEffect(() => {
    const checkAuth = async () => {
      try {
        const accessToken = window.localStorage.getItem('shopsherpa_access_token') || ''
        if (!accessToken) {
          setUser({ isLoggedIn: false, role: '', name: '', accessToken: '' })
          return
        }

        const response = await fetch('/api/v1/auth/me', {
          credentials: 'include',
          headers: {
            'Authorization': `Bearer ${accessToken}`,
          },
        })

        if (!response.ok) {
          // If token is invalid, clear auth state
          window.localStorage.removeItem('shopsherpa_access_token')
          setUser({
            isLoggedIn: false,
            role: '',
            name: '',
            accessToken: '',
          })
          setShowAuth('login')
          return
        }

        const data = await readResponse(response)

        if ('user' in data && data.user?.id) {
          setUser({
            isLoggedIn: true,
            role: normalizeRole(data.user.role),
            name: data.user.full_name || 'User',
            accessToken,
          })
        }
      } catch (err) {
        console.error('Authentication check failed:', err)
        // On auth failure, reset to login screen
        window.localStorage.removeItem('shopsherpa_access_token')
        setUser({
          isLoggedIn: false,
          role: '',
          name: '',
          accessToken: '',
        })
        setShowAuth('login')
      }
    }

    checkAuth()
  }, [])

// Login
  const handleLogin = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const formData = new FormData(e.currentTarget)

      const response = await fetch('/api/v1/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: formData.get('email'),
          password: formData.get('password'),
        }),
        credentials: 'include',
      })

      const data = await readResponse(response)

      if (!response.ok || !data.user) {
        throw new Error(getErrorMessage(data, 'Login failed.'))
      }

      // Store the access_token for authenticated requests
      const accessToken = data.access_token
      if (!accessToken) {
        throw new Error('Login failed: server did not return a session.')
      }
      window.localStorage.setItem('shopsherpa_access_token', accessToken)

      setUser({
        isLoggedIn: true,
        role: normalizeRole(data.user.role),
        name: data.user.full_name || 'User',
        accessToken,
      })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong.')
    } finally {
      setLoading(false)
    }
  }

// Register
const handleRegister = async (e: React.FormEvent<HTMLFormElement>) => {
  e.preventDefault()
  setError('')
  setLoading(true)

  try {
    const formData = new FormData(e.currentTarget)

    const userData = {
      full_name: formData.get('full_name'),
      email: formData.get('email'),
      password: formData.get('password'),
      organization_name: formData.get('organization_name'),
      role: formData.get('role'),
    }

    const response = await fetch('/api/v1/auth/register', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userData),
      credentials: 'include',
    })

    const data = await readResponse(response)

    if (!response.ok || !data.id) {
      throw new Error(getErrorMessage(data, 'Registration failed.'))
    }

    // Show success message and switch to login screen
    // Registration does not return an access_token, so user is not logged in
    setShowAuth('login')
    setError('')
  } catch (err) {
    setError(err instanceof Error ? err.message : 'Something went wrong.')
  } finally {
    setLoading(false)
  }
  }


  // Logout
  const handleLogout = async () => {
    try {
      // Clear the access token from state
      window.localStorage.removeItem('shopsherpa_access_token')
      setUser({
        isLoggedIn: false,
        role: '',
        name: '',
        accessToken: '',
      })
      setShowAuth('login')
      setError('')
      // Call backend logout to clear the session cookie
      await fetch('/api/v1/auth/logout', {
        method: 'POST',
        credentials: 'include',
      })
    } catch (err) {
      console.error('Logout request failed:', err)
      // Still reset local state even if backend request fails
      window.localStorage.removeItem('shopsherpa_access_token')
      setUser({
        isLoggedIn: false,
        role: '',
        name: '',
        accessToken: '',
      })
      setShowAuth('login')
      setError('')
    }
  }

  // Authentication screen
  if (!user.isLoggedIn) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-purple-100 to-pink-50 flex items-center justify-center p-4">
        <div
          className="bg-white rounded-2xl p-8 shadow-2xl max-w-md w-full text-center border"
          style={{ borderColor: '#e2d5f1' }}
        >
          <h1 className="text-2xl font-bold text-gray-900 mb-2">
            Welcome to ShopSherpa
          </h1>

          <p className="text-gray-500 mb-6">
            Your intelligent shopping and sourcing assistant.
          </p>

          {error && (
            <div className="mb-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
              {error}
            </div>
          )}

          {showAuth === 'login' ? (
            <form onSubmit={handleLogin} className="space-y-4">
              <h2 className="text-lg font-medium text-gray-900">
                Sign in
              </h2>

              <input
                type="email"
                name="email"
                required
                autoComplete="email"
                placeholder="Enter your email"
                className="rounded-md border border-gray-300 shadow-sm block w-full px-3 py-2.5 text-gray-900 bg-gray-50"
              />

              <input
                type="password"
                name="password"
                required
                autoComplete="current-password"
                placeholder="Enter your password"
                className="rounded-md border border-gray-300 shadow-sm block w-full px-3 py-2.5 text-gray-900 bg-gray-50"
              />

              <button
                type="submit"
                disabled={loading}
                className="w-full rounded-md bg-indigo-600 py-2.5 px-5 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
              >
                {loading ? 'Signing in...' : 'Sign in'}
              </button>

              <p className="text-sm text-gray-500">
                Don't have an account?{' '}
                <button
                  type="button"
                  onClick={() => {
                    setShowAuth('register')
                    setError('')
                  }}
                  className="font-medium text-indigo-600 hover:underline"
                >
                  Create account
                </button>
              </p>
            </form>
          ) : (
            <form onSubmit={handleRegister} className="space-y-4">
              <h2 className="text-lg font-medium text-gray-900">
                Create account
              </h2>

              <input
                type="text"
                name="full_name"
                required
                autoComplete="name"
                placeholder="Full name"
                className="rounded-md border border-gray-300 shadow-sm block w-full px-3 py-2.5 text-gray-900 bg-gray-50"
              />

              <input
                type="email"
                name="email"
                required
                autoComplete="email"
                placeholder="Enter your email"
                className="rounded-md border border-gray-300 shadow-sm block w-full px-3 py-2.5 text-gray-900 bg-gray-50"
              />

              <input
                type="password"
                name="password"
                required
                autoComplete="new-password"
                placeholder="Create a password"
                className="rounded-md border border-gray-300 shadow-sm block w-full px-3 py-2.5 text-gray-900 bg-gray-50"
              />
              <input
                type="text"
                name="organization_name"
                required
                placeholder="Organization or Business Name"
                className="rounded-md border border-gray-300 shadow-sm block w-full px-3 py-2.5 text-gray-900 bg-gray-50"
                value={organization_name}
                onChange={(e) => setOrganization_name(e.target.value)}
              />

              <select
                name="role"
                required
                defaultValue=""
                className="rounded-md border border-gray-300 shadow-sm block w-full px-3 py-2.5 text-gray-900 bg-gray-50"
              >
                <option value="" disabled>
                  Select role
                </option>
                <option value="buyer">I'm a Buyer</option>
                <option value="merchant">I'm a Merchant</option>
              </select>

              <button
                type="submit"
                disabled={loading}
                className="w-full rounded-md bg-indigo-600 py-2.5 px-5 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
              >
                {loading ? 'Creating account...' : 'Create account'}
              </button>

              <p className="text-sm text-gray-500">
                Already have an account?{' '}
                <button
                  type="button"
                  onClick={() => {
                    setShowAuth('login')
                    setError('')
                  }}
                  className="font-medium text-indigo-600 hover:underline"
                >
                  Sign in
                </button>
              </p>
            </form>
          )}
        </div>
      </div>
    )
  }

  // Dashboard screen
  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 min-h-16 flex items-center justify-between px-6 py-3 shadow-lg">
        <h1 className="text-xl font-bold text-white">
          ShopSherpa
        </h1>

        <div className="flex items-center gap-4">
          <span className="text-white text-sm">
            {user.name}
          </span>

          <button
            onClick={handleLogout}
            className="rounded-md bg-white/20 px-3 py-2 text-sm text-white hover:bg-white/30"
          >
            Logout
          </button>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-4 py-8">
        {user.role === 'merchant' ? (
          <section className="rounded-xl bg-white p-8 shadow-sm">
            <h2 className="text-2xl font-bold text-gray-900 mb-3">
              Merchant Dashboard
            </h2>
            <p className="text-gray-600">
              Welcome, {user.name}. Your merchant workspace will appear here.
            </p>
          </section>
        ) : (
          <section className="rounded-xl bg-white p-8 shadow-sm">
            <h2 className="text-2xl font-bold text-gray-900 mb-3">
              Buyer Dashboard
            </h2>
            <p className="text-gray-600">
              Welcome, {user.name}. Search products, compare offers, and request quotes.
            </p>
          </section>
        )}
      </main>
    </div>
  )
}

export default App