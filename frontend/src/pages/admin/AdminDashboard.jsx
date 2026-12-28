import { useEffect, useState } from 'react'
import api from '../../services/api'
import { formatApiError } from '../../utils/errorFormatter'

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
    ])
      .then(([d, s, t, p]) => {
        setData({ ...d.data, top_careers: t.data.items, participation: p.data })
        setStudents(s.data.items || [])
      })
      .catch((err) => {
        const { message } = formatApiError(err)
        setError(message || 'Failed to load admin data')
      })
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p className="text-gray-600">Loading admin data...</p>
  if (error) return (
    <div className="max-w-md mx-auto mt-20 bg-white p-8 rounded shadow text-center">
      <h2 className="text-lg font-bold text-red-600 mb-2">Could not load admin data</h2>
      <p className="text-gray-600 mb-6">{error}</p>
      <button
        onClick={() => window.location.reload()}
        className="bg-indigo-600 text-white px-6 py-2 rounded"
      >
        Reload
      </button>
    </div>
  )

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Admin Dashboard</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-white p-4 rounded shadow">
          <div className="text-sm text-gray-500">Students</div>
          <div className="text-xl font-bold">{data?.total_students ?? 0}</div>
        </div>
        <div className="bg-white p-4 rounded shadow">
          <div className="text-sm text-gray-500">Careers</div>
          <div className="text-xl font-bold">{data?.total_careers ?? 0}</div>
        </div>
        <div className="bg-white p-4 rounded shadow">
          <div className="text-sm text-gray-500">Recommendations</div>
          <div className="text-xl font-bold">{data?.total_recommendations ?? 0}</div>
        </div>
        <div className="bg-white p-4 rounded shadow">
          <div className="text-sm text-gray-500">Participation</div>
          <div className="text-xl font-bold">{data?.students_with_recommendations ?? 0}/{data?.total_students ?? 0}</div>
        </div>
      </div>
      <div className="bg-white p-4 rounded shadow mb-6">
        <h2 className="font-semibold mb-2">Top Recommended Careers</h2>
        <ul className="text-sm">
          {(data?.top_careers || []).map((c) => (
            <li key={c.career_id}>{c.career_title} ({c.recommendation_count})</li>
          ))}
        </ul>
      </div>
      <div className="bg-white p-4 rounded shadow">
        <h2 className="font-semibold mb-2">Students</h2>
        <table className="w-full text-sm">
          <thead>
            <tr><th>Name</th><th>Email</th><th>Created</th></tr>
          </thead>
          <tbody>
            {students.map((u) => (
              <tr key={u.id}><td>{u.name}</td><td>{u.email}</td><td>{u.created_at}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
