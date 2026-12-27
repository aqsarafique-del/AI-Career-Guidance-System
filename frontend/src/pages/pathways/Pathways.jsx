import { useState } from 'react'
import api from '../../services/api'

export default function Pathways() {
  const [start, setStart] = useState('')
  const [goal, setGoal] = useState('')
  const [bfs, setBfs] = useState(null)
  const [astar, setAstar] = useState(null)
  const [error, setError] = useState('')

  const runBfs = async () => {
    setError(''); setBfs(null); setAstar(null)
    try {
      const r = await api.get('/pathways/bfs', { params: { start, target: goal || undefined } })
      setBfs(r.data)
    } catch (e) { setError(e.response?.data?.detail || 'BFS failed') }
  }

  const runAstar = async () => {
    setError(''); setBfs(null); setAstar(null)
    try {
      const r = await api.get('/pathways/astar', { params: { start, goal } })
      setAstar(r.data)
    } catch (e) { setError(e.response?.data?.detail || 'A* failed') }
  }

  const renderPath = (r, algo) => {
    if (!r) return null
    return (
      <div className="bg-white p-4 rounded shadow mt-4">
        <h2 className="font-semibold">{algo}</h2>
        <p className="text-sm">Found: {r.found} · Path: {(r.path || []).join(' → ')}</p>
        <p className="text-sm">Cost: {r.total_cost ?? '—'}</p>
      </div>
    )
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Pathway Exploration</h1>
      <div className="bg-white p-6 rounded shadow space-y-3">
        <input className="border p-2 rounded w-full" placeholder="Start node ID" value={start} onChange={(e) => setStart(e.target.value)} />
        <input className="border p-2 rounded w-full" placeholder="Goal node ID (optional)" value={goal} onChange={(e) => setGoal(e.target.value)} />
        <div className="flex gap-2">
          <button onClick={runBfs} className="bg-blue-600 text-white px-4 py-2 rounded">BFS</button>
          <button onClick={runAstar} className="bg-indigo-600 text-white px-4 py-2 rounded">A*</button>
        </div>
      </div>
      {error && <p className="text-red-600 mt-4">{error}</p>}
      {bfs && renderPath(bfs, 'BFS')}
      {astar && renderPath(astar, 'A*')}
    </div>
  )
}
