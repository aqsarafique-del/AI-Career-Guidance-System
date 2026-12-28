import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../services/api'
import { formatApiError } from '../../utils/errorFormatter'
import Card from '../../components/ui/Card'
import Button from '../../components/ui/Button'
import EmptyState from '../../components/ui/EmptyState'
import LoadingState from '../../components/ui/LoadingState'
import Input from '../../components/ui/Input'

export default function Careers() {
  const [items, setItems] = useState([])
  const [q, setQ] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadCareers = async (query = '') => {
    setLoading(true)
    setError('')
    try {
      const r = await api.get('/careers/search', { params: { q: query.trim(), limit: 20 } })
      setItems(r.data.items || [])
    } catch (e) {
      const { message } = formatApiError(e)
      setError(message || 'Failed to load careers')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadCareers()
  }, [])

  const search = async (e) => {
    e.preventDefault()
    await loadCareers(q)
  }

  if (loading) return <LoadingState message="Loading careers..." />

  if (error) {
    return (
      <div className="max-w-5xl mx-auto py-8">
        <h1 className="text-2xl font-bold text-text-main mb-6">Explore Careers</h1>
        <div className="p-6 bg-red-50 border border-red-100 rounded-xl text-red-700">{error}</div>
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto py-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-text-main mb-2">Explore Careers</h1>
        <p className="text-text-secondary">
          Browse careers from our database to discover opportunities that match your interests.
        </p>
      </div>

      <form onSubmit={search} className="mb-8 flex gap-2">
        <Input
          label="Search careers"
          placeholder="e.g. software engineer, nurse, teacher"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          className="flex-1"
        />
        <Button variant="primary" type="submit">
          Search
        </Button>
      </form>

      {items.length === 0 && (
        <EmptyState
          title="No careers found"
          description={q ? `No careers match "${q}". Try a different search term.` : "There are no careers available right now."}
          action={() => loadCareers('')}
          actionLabel="Browse all careers"
          icon={
            <svg className="w-8 h-8 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          }
        />
      )}

      {items.length > 0 && (
        <div className="grid gap-4">
          {items.map((c) => (
            <Card key={c.id} className="hover:shadow-md transition-shadow group">
              <Link
                to={`/careers/${encodeURIComponent(c.id)}`}
                className="block"
              >
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="text-lg font-bold text-text-main group-hover:text-teal-primary transition-colors">
                      {c.title}
                    </h3>
                    <p className="text-sm text-text-secondary">{c.source} · {c.source_id}</p>
                  </div>
                  <span className="text-teal-accent font-medium">View details →</span>
                </div>
              </Link>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
