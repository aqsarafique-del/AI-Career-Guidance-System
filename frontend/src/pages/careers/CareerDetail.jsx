import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import api from '../../services/api'
import { formatApiError } from '../../utils/errorFormatter'
import Card from '../../components/ui/Card'
import Button from '../../components/ui/Button'
import Chip from '../../components/ui/Chip'
import LoadingState from '../../components/ui/LoadingState'

export default function CareerDetail() {
  const { careerId } = useParams()
  const [career, setCareer] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get(`/careers/${encodeURIComponent(careerId)}`)
      .then((r) => setCareer(r.data))
      .catch((e) => {
        const { message } = formatApiError(e)
        setError(message || 'Career not found')
      })
      .finally(() => setLoading(false))
  }, [careerId])

  if (loading) return <LoadingState message="Loading career details..." />

  if (error) {
    return (
      <div className="max-w-2xl mx-auto py-12 text-center">
        <div className="p-6 bg-red-50 border border-red-100 rounded-xl text-red-700 inline-block">
          <p>{error}</p>
          <Button variant="primary" onClick={() => window.location.reload()} className="mt-4">
            Reload
          </Button>
        </div>
      </div>
    )
  }

  const renderList = (label, items, icon) => {
    const list = Array.isArray(items) ? items : []
    if (list.length === 0) return null
    return (
      <div key={label} className="mb-6">
        <div className="flex items-center gap-2 mb-3">
          {icon}
          <h3 className="text-lg font-bold text-text-main">{label}</h3>
        </div>
        <div className="flex flex-wrap gap-2">
          {list.map((item) => (
            <Chip key={item.id || item.label} label={item.label || item} />
          ))}
        </div>
      </div>
    )
  }

  const icons = {
    skills: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    ),
    knowledge: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
      </svg>
    ),
    abilities: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
      </svg>
    ),
    interests: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.384-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
      </svg>
    ),
    qualifications: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
      </svg>
    ),
    domains: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 7a2 2 0 012-2h2a2 2 0 012 2v6a2 2 0 01-2 2H6a2 2 0 01-2-2V7zm2 12a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2v6a2 2 0 01-2 2H6z" />
      </svg>
    ),
    work_styles: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
      </svg>
    ),
  }

  return (
    <div className="max-w-3xl mx-auto py-8">
      <Link to="/careers" className="inline-flex items-center gap-2 text-sm text-teal-primary mb-6">
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 19l-7-7 7-7" />
        </svg>
        Back to careers
      </Link>

      <div className="flex flex-col lg:flex-row gap-8">
        <div className="lg:w-1/3">
          <Card>
            <div className="flex items-center gap-4">
              <div className="w-16 h-16 rounded-2xl bg-teal-light flex items-center justify-center text-teal-primary font-bold text-2xl">
                {career.title.charAt(0)}
              </div>
              <div>
                <span className="text-xs font-semibold text-teal-primary uppercase tracking-wide">
                  {career.source} · {career.source_id}
                </span>
              </div>
            </div>
            <h1 className="text-3xl font-bold text-text-main mt-4 mb-2">{career.title}</h1>
            <p className="text-text-secondary">{career.provenance}</p>
            <div className="mt-6">
              <Link
                to={`/pathways?target=${encodeURIComponent(careerId)}`}
                className="w-full py-3 text-center text-teal-primary font-semibold border border-teal-accent rounded-xl hover:bg-teal-primary hover:text-white transition-colors"
              >
                Explore career pathway
              </Link>
            </div>
          </Card>
        </div>

        <div className="lg:w-2/3">
          <Card>
            <h2 className="text-xl font-bold text-text-main mb-6">About this career</h2>

            {renderList('Skills', career.skills, icons.skills)}
            {renderList('Knowledge', career.knowledge, icons.knowledge)}
            {renderList('Abilities', career.abilities, icons.abilities)}
            {renderList('Interests', career.interests, icons.interests)}
            {renderList('Qualifications', career.qualifications, icons.qualifications)}
            {renderList('Work styles', career.work_styles, icons.work_styles)}
            {renderList('Career domains', career.domains, icons.domains)}
          </Card>
        </div>
      </div>
    </div>
  )
}
