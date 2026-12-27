import { useEffect, useState } from 'react'
import api from '../../services/api'

export default function AdminDashboard() {
  const [data, setData] = useState(null)
  const [students, setStudents] = useState([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.get('/admin/dashboard'),
      api.get('/admin/students?limit=20'),
      api.get('/admin/reports/top-careers'),
      api.get('/admin/reports/participation'),
    ]).then(([d, s, t, p]) => {
      setData({ ...d.data, top_careers: t.data.items, participation: p.data })
      setStudents(s.data.items)
    }).catch(() => setError('Failed to load admin data'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p>Loading...</p>
  if (error) return <p className="text-red-600">{error}</p>

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Admin Dashboard</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-white p-4 rounded shadow"><div className="text-sm text-gray-500">Students</div><div className="text-xl font-bold">{data.total_students}</div></div>
        <div className="bg-white p-4 rounded shadow"><div className="text-sm text-gray-500">Careers</div><div className="text-xl font-bold">{data.total_careers}</div></div>
        <div className="bg-white p-4 rounded shadow"><div className="text-sm text-gray-500">Recommendations</div><div className="text-xl font-bold">{data.total_recommendations}</div></div>
        <div className="bg-white p-4 rounded shadow"><div className="text-sm text-gray-500">Participation</div><div className="text-xl font-bold">{data.students_with_recommendations}/{data.total_students}</div></div>
      </div>
      <div className="bg-white p-4 rounded shadow mb-6">
        <h2 className="font-semibold mb-2">Top Recommended Careers</h2>
        <ul className="text-sm">
          {(data.top_careers || []).map((c) => <li key={c.career_id}>{c.career_title} ({c.recommendation_count})</li>)}
        </ul>
      </div>
      <div className="bg-white p-4 rounded shadow">
        <h2 className="font-semibold mb-2">Students</h2>
        <table className="w-full text-sm">
          <thead><tr><th>Name</th><th>Email</th><th>Created</th></tr></thead>
          <tbody>{students.map((u) => <tr key={u.id}><td>{u.name}</td><td>{u.email}</td><td>{u.created_at}</td></tr>)}</tbody>
        </table>
      </div>
    </div>
  )
}
PYEOF_PLACEHOLDER = None