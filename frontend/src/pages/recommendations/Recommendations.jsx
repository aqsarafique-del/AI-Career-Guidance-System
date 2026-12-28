import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../services/api'
import { formatApiError } from '../../utils/errorFormatter'
import Card from '../../components/ui/Card'
import Button from '../../components/ui/Button'
import Chip from '../../components/ui/Chip'
import Badge from '../../components/ui/Badge'
import EmptyState from '../../components/ui/EmptyState'
import LoadingState from '../../components/ui/LoadingState'

export default function Recommendations() {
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
      const { message } = formatApiError(e)
      setError(message || 'Failed to load recommendations')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  if (loading) return <LoadingState message="Finding your best career matches..." />

  if (error) {
    return (
      <div className="max-w-4xl mx-auto py-8">
        <h1 className="text-2xl font-bold text-text-main mb-6">Your Career Recommendations</h1>
        <div className="p-6 bg-red-50 border border-red-100 rounded-xl text-red-700">
          <p>{error}</p>
          <Button variant="primary" onClick={load} className="mt-4">Try again</Button>
        </div>
      </div>
    )
  }

  const results = data?.results || []

  if (results.length === 0) {
    return (
      <div className="max-w-4xl mx-auto py-8">
        <h1 className="text-2xl font-bold text-text-main mb-6">Your Career Recommendations</h1>
        <EmptyState
          title="No recommendations yet"
          description="Complete the career discovery questionnaire to get personalized career matches based on your interests, skills, and education."
          action={() => {
            // Navigate handled via callback
          }}
          actionLabel="Start questionnaire"
          icon={
            <svg className="w-8 h-8 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          }
        />
        <div className="mt-8 text-center">
          <Button variant="primary" onClick={() => { window.location.href = '/questionnaire' }}>
            Complete questionnaire
          </Button>
        </div>
      </div>
    )
  }

  const sortedResults = [...results].sort((a, b) => b.score - a.score)

  return (
    <div className="max-w-5xl mx-auto py-8">
      <div className="flex flex-col sm:flex-row justify-between items-end mb-8 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-text-main mb-2">Your Career Recommendations</h1>
          <p className="text-text-secondary">
            Based on your profile, here are careers that could be a great fit for you.
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={load} className="px-4 py-2">
            Refresh
          </Button>
        </div>
      </div>

      <div className="grid gap-6">
        {sortedResults.map((r) => (
          <Card key={r.career_id} className="hover:shadow-md transition-shadow group">
            <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 mb-4">
              <div>
                <h2 className="text-xl font-bold text-text-main">{r.career_title}</h2>
                <p className="text-sm text-text-secondary">
                  {r.source} · {r.source_id}
                </p>
              </div>
              <Badge label="Match" score={r.score} />
            </div>

            <div className="mb-4">
              <p className="text-text-main leading-relaxed">{r.explanation}</p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
              <div className="p-3 rounded-xl bg-teal-bg border border-border">
                <p className="text-xs font-semibold text-teal-primary uppercase tracking-wide">Matched skills</p>
                <div className="flex flex-wrap gap-2 mt-2">
                  {r.matched_skills?.slice(0, 4).map((s) => (
                    <Chip key={s.id} label={s.label} />
                  ))}
                  {r.matched_skills?.length > 4 && (
                    <span className="text-xs text-text-secondary">+{r.matched_skills.length - 4} more</span>
                  )}
                </div>
              </div>
              <div className="p-3 rounded-xl bg-teal-bg border border-border">
                <p className="text-xs font-semibold text-teal-primary uppercase tracking-wide">Knowledge match</p>
                <div className="flex flex-wrap gap-2 mt-2">
                  {r.matched_knowledge?.slice(0, 4).map((k) => (
                    <Chip key={k.id} label={k.label} />
                  ))}
                  {r.matched_knowledge?.length > 4 && (
                    <span className="text-xs text-text-secondary">+{r.matched_knowledge.length - 4} more</span>
                  )}
                </div>
              </div>
              <div className="p-3 rounded-xl bg-teal-bg border border-border">
                <p className="text-xs font-semibold text-teal-primary uppercase tracking-wide">Abilities match</p>
                <div className="flex flex-wrap gap-2 mt-2">
                  {r.matched_abilities?.slice(0, 4).map((a) => (
                    <Chip key={a.id} label={a.label} />
                  ))}
                  {r.matched_abilities?.length > 4 && (
                    <span className="text-xs text-text-secondary">+{r.matched_abilities.length - 4} more</span>
                  )}
                </div>
              </div>
              <div className="p-3 rounded-xl bg-teal-bg border border-border">
                <p className="text-xs font-semibold text-teal-primary uppercase tracking-wide">Work styles</p>
                <div className="flex flex-wrap gap-2 mt-2">
                  {r.matched_work_styles?.slice(0, 4).map((w) => (
                    <Chip key={w.id} label={w.label} />
                  ))}
                  {r.matched_work_styles?.length > 4 && (
                    <span className="text-xs text-text-secondary">+{r.matched_work_styles.length - 4} more</span>
                  )}
                </div>
              </div>
            </div>

            {r.missing_essential_skills?.length > 0 && (
              <div className="p-4 rounded-xl bg-amber-50 border border-amber-100 mb-4">
                <p className="text-xs font-semibold text-amber-800 mb-2">Skills to develop</p>
                <div className="flex flex-wrap gap-2">
                  {r.missing_essential_skills.map((s) => (
                    <Chip key={s.id} label={s.label} />
                  ))}
                </div>
              </div>
            )}

            <Link
              to={`/careers/${encodeURIComponent(r.career_id)}`}
              className="w-full py-2.5 text-center text-teal-primary font-semibold border border-teal-accent rounded-xl hover:bg-teal-primary hover:text-white transition-colors"
            >
              Explore career
            </Link>
          </Card>
        ))}
      </div>
    </div>
  )
}
