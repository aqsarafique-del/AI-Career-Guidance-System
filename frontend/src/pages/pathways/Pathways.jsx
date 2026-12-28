import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../services/api'
import { formatApiError } from '../../utils/errorFormatter'
import Card from '../../components/ui/Card'
import Button from '../../components/ui/Button'
import Chip from '../../components/ui/Chip'
import EmptyState from '../../components/ui/EmptyState'
import LoadingState from '../../components/ui/LoadingState'

const EDUCATION_TO_QUALIFICATION = {
  'High School': 'ONET:edu:4',
  'Associate': 'ONET:edu:6',
  'Bachelor': 'ONET:edu:8',
  'Master': 'ONET:edu:10',
  'Doctorate': 'ONET:edu:12',
}

const ROADMAP_STEPS = [
  { key: 'education', label: 'Your education', desc: 'Starting point based on your education level' },
  { key: 'subjects', label: 'Subjects & courses', desc: 'Relevant academic foundation' },
  { key: 'skills', label: 'Skills development', desc: 'Build the skills employers want' },
  { key: 'career', label: 'Target career', desc: 'Your destination role' },
]

export default function Pathways() {
  const [profile, setProfile] = useState(null)
  const [recommendations, setRecommendations] = useState([])
  const [targetCareer, setTargetCareer] = useState(null)
  const [pathway, setPathway] = useState(null)
  const [algorithm, setAlgorithm] = useState('astar')
  const [loading, setLoading] = useState({ profile: false, pathway: false })
  const [error, setError] = useState('')
  const [showAiInfo, setShowAiInfo] = useState(false)

  const loadProfile = async () => {
    setLoading({ ...loading, profile: true })
    try {
      const [profResp, recResp] = await Promise.all([
        api.get('/profile'),
        api.post('/recommendations'),
      ])
      setProfile(profResp.data)
      setRecommendations(recResp.data.results || [])
    } catch (e) {
      const { message } = formatApiError(e)
      setError(message || 'Failed to load your profile')
    } finally {
      setLoading({ ...loading, profile: false })
    }
  }

  useEffect(() => {
    loadProfile()
  }, [])

  const getStartNode = () => {
    if (!profile?.education_level) return null
    return EDUCATION_TO_QUALIFICATION[profile.education_level] || null
  }

  const computePathway = async () => {
    const start = getStartNode()
    const target = targetCareer?.career_id
    if (!start || !target) {
      setError('Please select a target career and ensure your education level is set.')
      return
    }

    setLoading({ ...loading, pathway: true })
    setError('')
    try {
      const endpoint = algorithm === 'astar' ? '/pathways/astar' : '/pathways/bfs'
      const params = algorithm === 'astar'
        ? { start, goal: target }
        : { start, target }
      const r = await api.get(endpoint, { params })
      setPathway(r.data)
    } catch (e) {
      const { message } = formatApiError(e)
      setError(message || 'Could not compute pathway')
    } finally {
      setLoading({ ...loading, pathway: false })
    }
  }

  if (loading.profile) return <LoadingState message="Loading your profile..." />

  if (error) {
    return (
      <div className="max-w-2xl mx-auto py-12 text-center">
        <div className="p-6 bg-red-50 border border-red-100 rounded-xl text-red-700 inline-block">
          <p>{error}</p>
          <Button variant="primary" onClick={loadProfile} className="mt-4">Try again</Button>
        </div>
      </div>
    )
  }

  if (!profile) {
    return (
      <div className="max-w-2xl mx-auto py-12 text-center">
        <EmptyState
          title="No profile found"
          description="Complete the career discovery questionnaire first to generate your career pathway."
          action={() => { window.location.href = '/questionnaire' }}
          actionLabel="Start questionnaire"
          icon={
            <svg className="w-8 h-8 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          }
        />
      </div>
    )
  }

  const startNode = getStartNode()
  const hasRecommendations = recommendations.length > 0

  return (
    <div className="max-w-5xl mx-auto py-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-text-main mb-2">Your Career Pathway</h1>
        <p className="text-text-secondary">
          A visual roadmap from your education to your target career, built using intelligent
          pathfinding through our career knowledge graph.
        </p>
      </div>

      {!startNode && (
        <div className="mb-6 p-4 bg-amber-50 border border-amber-100 rounded-xl text-amber-800">
          <p className="text-sm">
            Please set your education level in your <Link to="/questionnaire">profile</Link> to generate a pathway.
          </p>
        </div>
      )}

      {!hasRecommendations && (
        <div className="mb-6 p-4 bg-amber-50 border border-amber-100 rounded-xl text-amber-800">
          <p className="text-sm">
            Complete the <Link to="/questionnaire">career discovery questionnaire</Link> to get career recommendations.
          </p>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div className="lg:col-span-4">
          <Card>
            <h3 className="font-bold text-text-main mb-4">Choose your target career</h3>
            <p className="text-sm text-text-secondary mb-4">
              Select a career from your recommendations to see the pathway.
            </p>
            <div className="space-y-3">
              {recommendations.map((r) => (
                <button
                  key={r.career_id}
                  onClick={() => setTargetCareer(r)}
                  className={`w-full py-3 px-4 rounded-xl border transition-all text-left ${
                    targetCareer?.career_id === r.career_id
                      ? 'bg-teal-primary border-teal-primary text-white'
                      : 'bg-white border-border text-text-main hover:border-teal-accent hover:bg-teal-bg'
                  }`}
                >
                  <div className="font-semibold">{r.career_title}</div>
                  <div className="text-xs text-text-secondary mt-1">
                    Match: {(r.score * 100).toFixed(0)}%
                  </div>
                </button>
              ))}
            </div>
          </Card>

          {showAiInfo && (
            <Card className="mt-6">
              <h3 className="font-bold text-text-main mb-3 flex items-center gap-2">
                <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                How our AI works
              </h3>
              <p className="text-sm text-text-secondary mb-3">
                Our system uses two pathfinding algorithms to explore your career journey:
              </p>
              <div className="space-y-3">
                <div className="flex gap-3">
                  <div className="w-8 h-8 rounded-full bg-teal-light flex items-center justify-center flex-shrink-0">
                    <span className="text-xs font-bold text-teal-primary">BFS</span>
                  </div>
                  <div>
                    <p className="font-semibold text-text-main">Breadth-First Search</p>
                    <p className="text-xs text-text-secondary">
                      Explores all possible pathways step by step, finding the shortest route by number of connections.
                    </p>
                  </div>
                </div>
                <div className="flex gap-3">
                  <div className="w-8 h-8 rounded-full bg-teal-light flex items-center justify-center flex-shrink-0">
                    <span className="text-xs font-bold text-teal-primary">A*</span>
                  </div>
                  <div>
                    <p className="font-semibold text-text-main">A* Search</p>
                    <p className="text-xs text-text-secondary">
                      Searches for the most efficient route by considering both steps taken and estimated remaining distance.
                    </p>
                  </div>
                </div>
              </div>
            </Card>
          )}
        </div>

        <div className="lg:col-span-8">
          <Card>
            <div className="flex items-center justify-between mb-6">
              <div>
                <h3 className="font-bold text-text-main">{targetCareer ? targetCareer.career_title : 'Select a career to see your pathway'}</h3>
                <p className="text-sm text-text-secondary">
                  From {profile.education_level || 'your education'} → to your target career
                </p>
              </div>
              <div className="flex gap-2">
                <Button variant="ghost" size="sm" onClick={() => setShowAiInfo(!showAiInfo)} disabled={!startNode || !hasRecommendations}>
                  How it works
                </Button>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-text-secondary">Algorithm:</span>
                  <select
                    value={algorithm}
                    onChange={(e) => setAlgorithm(e.target.value)}
                    className="text-xs px-2 py-1.5 rounded border border-border bg-white"
                  >
                    <option value="astar">A* (smart route)</option>
                    <option value="bfs">BFS (explore all)</option>
                  </select>
                </div>
                <Button
                  variant="primary"
                  onClick={computePathway}
                  disabled={loading.pathway || !startNode || !targetCareer}
                  className="px-4 py-2"
                >
                  {loading.pathway ? 'Computing...' : 'Generate pathway'}
                </Button>
              </div>
            </div>

            {!pathway && !targetCareer && (
              <div className="text-center py-12">
                <svg className="w-16 h-16 text-teal-light mx-auto mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 7a2 2 0 012-2h2a2 2 0 012 2v6a2 2 0 01-2 2H6a2 2 0 01-2-2V7zm2 12a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2v6a2 2 0 01-2 2H6z" />
                </svg>
                <p className="text-text-secondary">Select a target career to see your pathway</p>
              </div>
            )}

            {pathway && (
              <>
                <div className="mb-6">
                  <div className="flex items-center gap-2 mb-3">
                    <span className="w-2 h-2 rounded-full bg-teal-primary"></span>
                    <span className="font-semibold text-text-main">Your pathway</span>
                    {pathway.found ? (
                      <span className="text-xs text-teal-600 font-medium">Path found · {((pathway.path || []).length - 1)} steps</span>
                    ) : (
                      <span className="text-xs text-red-600 font-medium">No direct path found</span>
                    )}
                  </div>
                  <div className="relative">
                    <div className="absolute left-3 top-0 bottom-0 w-0.5 bg-border"></div>
                    {ROADMAP_STEPS.map((step, i) => {
                      const completed = i < (pathway.path?.length || 0) - 1
                      const isCurrent = i === (pathway.path?.length || 0) - 1
                      return (
                        <div key={step.key} className="relative z-10 flex items-center gap-3 mb-8 last:mb-0">
                          <div className={`w-10 h-10 rounded-full flex items-center justify-center shrink-0 ${
                            completed
                              ? 'bg-teal-primary text-white border-teal-primary'
                              : isCurrent
                              ? 'bg-teal-accent text-white border-teal-accent'
                              : 'bg-white border-border text-text-secondary'
                          } border`}
                          >
                            <span className="text-sm font-medium">{i + 1}</span>
                          </div>
                          <div>
                            <p className={`font-semibold ${
                              completed ? 'text-teal-primary' : 'text-text-main'
                            }`}>{step.label}</p>
                            <p className="text-xs text-text-secondary">{step.desc}</p>
                          </div>
                        </div>
                      )
                    })}
                  </div>
                </div>

                <div className="bg-teal-bg rounded-xl p-6 border border-teal-light">
                  <h3 className="font-bold text-teal-primary mb-3">Path summary</h3>
                  <p className="text-sm text-text-secondary">
                    {pathway.found
                      ? `The system found a suitable pathway from your education level to {targetCareer.career_title} with {pathway.path?.length} steps.`
                      : 'No direct pathway was found, but you can still explore related careers.'}
                  </p>
                  {pathway.path && pathway.path.length > 0 && (
                    <div className="mt-4 flex flex-wrap gap-2">
                      {pathway.path.map((nodeId, i) => {
                        const isLast = i === pathway.path.length - 1
                        return (
                          <Chip
                            key={nodeId}
                            label={nodeId.replace(/^ONET:/, '')}
                            selected={isLast}
                          />
                        )
                      })}
                    </div>
                  )}
                </div>
              </>
            )}
          </Card>
        </div>
      </div>
    </div>
  )
}
