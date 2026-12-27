import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../services/api'

export default function Careers() {
  const [items, setItems] = useState([])
  const [q, setQ] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/careers?limit=20').then((r) => setItems(r.data.items)).finally(() => setLoading(false))
  }, [])

  const search = async (e) => {
    e.preventDefault()
    const r = await api.get('/careers/search', { params: { q } })
    setItems(r.data.items)
  }

  if (loading) return <p>Loading...</p>

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Explore Careers</h1>
      <form onSubmit={search} className="flex gap-2 mb-4">
        <input className="border p-2 rounded flex-1" placeholder="Search careers" value={q} onChange={(e) => setQ(e.target.value)} />
        <button className="bg-indigo-600 text-white px-4 py-2 rounded">Search</button>
      </form>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {items.map((c) => (
          <Link key={c.id} to={`/careers/${encodeURIComponent(c.id)}`} className="bg-white p-5 rounded shadow hover:shadow-md">
            <div className="font-semibold">{c.title}</div>
            <div className="text-sm text-gray-500">{c.source} · {c.source_id}</div>
          </Link>
        ))}
      </div>
    </div>
  )
}
