import { Link, Outlet } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

export default function Layout() {
  const { user, logout } = useAuth()
  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow px-6 py-4 flex justify-between items-center">
        <Link to="/" className="text-xl font-bold text-indigo-600">AI Career Guidance</Link>
        <nav className="flex gap-4 items-center">
          {user ? (
            <>
              <Link to="/questionnaire" className="text-sm">Questionnaire</Link>
              <Link to="/profile" className="text-sm">Profile</Link>
              <Link to="/careers" className="text-sm">Careers</Link>
              <Link to="/pathways" className="text-sm">Pathways</Link>
              <Link to="/recommendations" className="text-sm">Recommendations</Link>
              {user.role === 'admin' && <Link to="/admin" className="text-sm">Admin</Link>}
              <button onClick={logout} className="text-sm text-red-600">Logout</button>
            </>
          ) : (
            <Link to="/login" className="text-sm text-indigo-600">Login</Link>
          )}
        </nav>
      </header>
      <main className="max-w-5xl mx-auto p-6">
        <Outlet />
      </main>
    </div>
  )
}
