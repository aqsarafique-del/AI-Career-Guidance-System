import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import FieldError from '../../components/common/FieldError'
import Button from '../../components/ui/Button'
import Card from '../../components/ui/Card'

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export default function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [fieldErrors, setFieldErrors] = useState({})
  const [loading, setLoading] = useState(false)
  const { login } = useAuth()
  const navigate = useNavigate()

  const validate = () => {
    const errors = {}
    if (!email.trim()) errors.email = 'Email is required.'
    else if (!EMAIL_RE.test(email)) errors.email = 'Please enter a valid email address.'
    if (!password) errors.password = 'Password is required.'
    setFieldErrors(errors)
    return Object.keys(errors).length === 0
  }

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    setFieldErrors({})

    if (!validate()) return

    setLoading(true)
    try {
      await login(email.trim().toLowerCase(), password)
      navigate('/dashboard')
    } catch (err) {
      const { message, fieldErrors: backendFieldErrors } = err.friendlyError || {}
      setError(message || 'Login failed')
      if (backendFieldErrors && Object.keys(backendFieldErrors).length > 0) {
        setFieldErrors(backendFieldErrors)
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-teal-bg flex items-center justify-center px-4">
      <Card padded={false} className="max-w-md w-full border-none shadow-xl overflow-hidden">
        <div className="bg-teal-primary p-8">
          <div className="flex items-center gap-2 mb-6">
            <svg className="w-7 h-7 text-teal-light" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.384-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
            </svg>
            <span className="text-xl font-bold text-teal-light">AI Career Guidance</span>
          </div>
          <h2 className="text-2xl font-bold text-teal-light mb-2">Welcome back</h2>
          <p className="text-teal-100 text-sm">Sign in to continue your career discovery journey</p>
        </div>
        <div className="p-8">
          {error && (
            <div className="mb-6 p-4 bg-red-50 border border-red-100 rounded-xl text-red-700 text-sm">
              {error}
            </div>
          )}
          <form onSubmit={submit} className="space-y-4">
            <div>
              <label className="block text-sm font-semibold text-text-main mb-1">Email address</label>
              <input
                className="w-full px-4 py-3 rounded-xl border border-border focus:outline-none focus:ring-2 focus:ring-teal-accent focus:border-teal-primary text-text-main bg-white"
                type="email"
                placeholder="you@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
              <FieldError message={fieldErrors.email} />
            </div>
            <div className="relative">
              <label className="block text-sm font-semibold text-text-main mb-1">Password</label>
              <input
                className="w-full px-4 py-3 rounded-xl border border-border pr-12 focus:outline-none focus:ring-2 focus:ring-teal-accent focus:border-teal-primary text-text-main bg-white"
                type={showPassword ? 'text' : 'password'}
                placeholder="••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
              <button
                type="button"
                className="absolute right-3 top-3 text-sm text-teal-accent"
                onClick={() => setShowPassword(!showPassword)}
              >
                {showPassword ? 'Hide' : 'Show'}
              </button>
              <FieldError message={fieldErrors.password} />
            </div>
            <Button
              type="submit"
              variant="primary"
              disabled={loading}
              className="w-full py-3"
            >
              {loading ? 'Signing in...' : 'Sign in'}
            </Button>
          </form>
          <p className="mt-6 text-sm text-center text-text-secondary">
            Don't have an account?{' '}
            <Link to="/register" className="text-teal-primary font-medium hover:underline">
              Create one
            </Link>
          </p>
        </div>
      </Card>
    </div>
  )
}
