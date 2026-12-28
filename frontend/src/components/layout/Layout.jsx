import { Link, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

const navItems = [
  { path: "/dashboard", label: "Dashboard" },
  { path: "/questionnaire", label: "Career Discovery" },
  { path: "/profile", label: "My Profile" },
  { path: "/careers", label: "Explore Careers" },
  { path: "/recommendations", label: "My Recommendations" },
  { path: "/pathways", label: "Career Pathways" },
]

export default function Layout() {
  const { user, logout } = useAuth()
  const location = useLocation()

  return (
    <div className="min-h-screen bg-teal-bg text-text-main">
      <header className="bg-white border-b border-border shadow-sm sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-6 py-4">
          <div className="flex justify-between items-center">
            <Link to="/" className="flex items-center gap-2 text-xl font-bold text-teal-primary">
              <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.384-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
              </svg>
              AI Career Guidance
            </Link>
            {user ? (
              <nav className="hidden md:flex gap-6 items-center">
                {navItems.map((item) => (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`text-sm font-medium transition-colors ${
                      location.pathname === item.path
                        ? "text-teal-primary"
                        : "text-text-secondary hover:text-teal-primary"
                    }`}
                  >
                    {item.label}
                  </Link>
                ))}
                {user.role === 'admin' && (
                  <Link
                    to="/admin"
                    className="text-sm font-medium text-text-secondary hover:text-teal-primary"
                  >
                    Admin
                  </Link>
                )}
                <button onClick={logout} className="text-sm font-medium text-red-600 hover:text-red-700">
                  Logout
                </button>
              </nav>
            ) : (
              <div className="flex gap-3">
                <Link to="/login" className="text-sm font-medium text-text-secondary hover:text-teal-primary">Login</Link>
                <Link to="/register" className="text-sm font-medium text-teal-primary hover:text-teal-accent underline">Register</Link>
              </div>
            )}
          </div>
        </div>
      </header>
      <main className="max-w-6xl mx-auto px-6 py-8">
        <Outlet />
      </main>
      <footer className="bg-white border-t border-border py-6 mt-12">
        <div className="max-w-6xl mx-auto px-6 text-center">
          <p className="text-sm text-text-secondary">
            AI Career Guidance System — helping students discover suitable careers
          </p>
        </div>
      </footer>
    </div>
  )
}
