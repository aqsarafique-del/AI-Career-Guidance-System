import { useAuth } from '../../context/AuthContext'
import { Link } from 'react-router-dom'

export default function Dashboard() {
  const { user } = useAuth()
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Welcome, {user?.name}</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link to="/questionnaire" className="bg-white p-6 rounded shadow hover:shadow-md">Questionnaire</Link>
        <Link to="/profile" className="bg-white p-6 rounded shadow hover:shadow-md">Profile</Link>
        <Link to="/careers" className="bg-white p-6 rounded shadow hover:shadow-md">Explore Careers</Link>
        <Link to="/pathways" className="bg-white p-6 rounded shadow hover:shadow-md">Pathways</Link>
        <Link to="/recommendations" className="bg-white p-6 rounded shadow hover:shadow-md">Recommendations</Link>
      </div>
    </div>
  )
}
