import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import api from '../../services/api'
import { formatApiError } from '../../utils/errorFormatter'
import Card from '../../components/ui/Card'
import Button from '../../components/ui/Button'
import LoadingState from '../../components/ui/LoadingState'

const APP_PURPOSE =
  "The AI Career Guidance System helps you discover suitable careers based on your interests, abilities, skills, knowledge, and education. It analyzes career information and explores possible pathways to help you make informed career decisions."

export default function Dashboard() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [profile, setProfile] = useState(null)
  const [recommendations, setRecommendations] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    setLoading(true)
    setError('')
    Promise.all([
      api.get('/profile').catch(() => null),
      api.post('/recommendations').catch(() => null),
    ])
      .then(async ([profResp, recResp]) => {
        if (profResp) setProfile(profResp.data)
        if (recResp) {
          const results = recResp.data.results || []
          setRecommendations(results)
        }
      })
      .catch((err) => {
        const { message } = formatApiError(err)
        setError(message || 'Failed to load your dashboard')
      })
      .finally(() => setLoading(false))
  }, [])

  const hasCompletedQuestionnaire =
    profile &&
    (profile.interests?.length > 0 || profile.skills?.length > 0 || profile.education_level)

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-text-main mb-2">
          Welcome back, {user?.name}
        </h1>
        <p className="text-text-secondary max-w-2xl">{APP_PURPOSE}</p>
      </div>

      {loading && <LoadingState message="Getting your dashboard ready..." />}

      {error && <div className="p-4 bg-red-50 border border-red-100 rounded-xl text-red-700">{error}</div>}

      {!loading && !error && (
        <>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            <Card>
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 rounded-xl bg-teal-light flex items-center justify-center">
                  <svg className="w-6 h-6 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                </div>
                <div>
                  <p className="text-xs text-text-secondary uppercase tracking-wide">Questionnaire</p>
                  <p className="font-bold text-text-main">
                    {hasCompletedQuestionnaire ? 'Completed' : 'Not started'}
                  </p>
                </div>
              </div>
              <div className="mt-6">
                {hasCompletedQuestionnaire ? (
                  <Link to="/questionnaire" className="w-full py-2 px-4 border border-border rounded-lg text-sm text-text-secondary hover:bg-teal-bg hover:text-teal-primary transition-colors">
                    Edit your profile
                  </Link>
                ) : (
                  <Button variant="primary" className="w-full py-2" onClick={() => navigate('/questionnaire')}>
                    Start discovery
                  </Button>
                )}
              </div>
            </Card>

            <Card>
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 rounded-xl bg-teal-light flex items-center justify-center">
                  <svg className="w-6 h-6 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <div>
                  <p className="text-xs text-text-secondary uppercase tracking-wide">Recommendations</p>
                  <p className="font-bold text-text-main">
                    {recommendations ? recommendations.length : 0} found
                  </p>
                </div>
              </div>
              <div className="mt-6">
                {recommendations && recommendations.length > 0 ? (
                  <Button variant="primary" className="w-full py-2" onClick={() => navigate('/recommendations')}>
                    View recommendations
                  </Button>
                ) : (
                  <Button variant="secondary" className="w-full py-2" onClick={() => navigate('/questionnaire')} disabled={!hasCompletedQuestionnaire}>
                    Complete questionnaire first
                  </Button>
                )}
              </div>
            </Card>

            <Card>
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 rounded-xl bg-teal-light flex items-center justify-center">
                  <svg className="w-6 h-6 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 7a2 2 0 012-2h2a2 2 0 012 2v6a2 2 0 01-2 2H6a2 2 0 01-2-2V7zm2 12a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2v6a2 2 0 01-2 2H6z" />
                  </svg>
                </div>
                <div>
                  <p className="text-xs text-text-secondary uppercase tracking-wide">Career Pathway</p>
                  <p className="font-bold text-text-main">
                    Not yet generated
                  </p>
                </div>
              </div>
              <div className="mt-6">
<Button variant="secondary" className="w-full py-2" onClick={() => navigate('/pathways')} disabled={!hasCompletedQuestionnaire}>
                Generate pathway
              </Button>
              </div>
            </Card>
          </div>

          <section className="bg-white rounded-2xl border border-border shadow-sm p-8">
            <h2 className="text-xl font-bold text-text-main mb-6">Explore Careers</h2>
            <p className="text-text-secondary mb-6">
              Browse careers from our database to see what opportunities match your interests.
            </p>
            <Button variant="secondary" className="px-6 py-3" onClick={() => navigate('/careers')}>
              Browse all careers
            </Button>
          </section>
        </>
      )}
    </div>
  )
}
