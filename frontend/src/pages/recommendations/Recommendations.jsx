import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../../services/api'

export default function Recommendations() {
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const load = async () => {
    setLoading(true)
    setError('')
    try {
      const r = await api.post('/recommendations')
      setData(r.data)
    } catch (e) {
      setError(e.response?.data?.detail || 'Failed to load recommendations')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Career Recommendations</h1>
      {loading && <p>Loading...</p>}
      {error && <p className="text-red-600">{error}</p>}
      {!loading && data && data.results?.length === 0 && <p>No recommendations found. Complete your questionnaire first.</p>}
      <div className="space-y-4">
        {data?.results?.map((r) => (
          <div key={r.career_id} className="bg-white p-6 rounded shadow">
            <div className="flex justify-between items-center mb-2">
              <h2 className="text-xl font-semibold">{r.career_title}</h2>
              <span className="text-indigo-600 font-bold">{(r.score * 100).toFixed(1)}%</span>
            </div>
            <p className="text-sm text-gray-500 mb-2">{r.source} · {r.source_id}</p>
            <p className="mb-2">{r.explanation}</p>
            {r.matched_skills?.length > 0 && <p className="text-sm"><strong>Matched skills:</strong> {r.matched_skills.map((x) => x.label).join(', ')}</p>}
            {r.missing_essential_skills?.length > 0 && <p className="text-sm text-red-600"><strong>Missing essential:</strong> {r.missing_essential_skills.map((x) => x.label).join(', ')}</p>}
            {r.optional_skills?.length > 0 && <p className="text-sm text-gray-500"><strong>Optional:</strong> {r.optional_skills.map((x) => x.label).join(', ')}</p>}
          </div>
        ))}
      </div>
      <button onClick={load} className="mt-4 px-4 py-2 bg-indigo-600 text-white rounded">Refresh</button>
    </div>
  )
}
