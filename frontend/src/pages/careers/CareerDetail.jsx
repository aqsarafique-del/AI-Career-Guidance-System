import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import api from '../../services/api'

export default function CareerDetail() {
  const { careerId } = useParams()
  const [career, setCareer] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get(`/careers/${encodeURIComponent(careerId)}`).then((r) => setCareer(r.data)).catch(() => setError('Career not found'))
  }, [careerId])

  if (error) return <p className="text-red-600">{error}</p>
  if (!career) return <p>Loading...</p>

  return (
    <div>
      <h1 className="text-2xl font-bold">{career.title}</h1>
      <p className="text-sm text-gray-500 mb-4">{career.source} · {career.source_id} · {career.provenance}</p>
      <div className="bg-white p-6 rounded shadow space-y-4">
        <section><h2 className="font-semibold">Skills</h2><p>{career.skills?.length ? career.skills.map((s) => s.label).join(', ') : 'None'}</p></section>
        <section><h2 className="font-semibold">Knowledge</h2><p>{career.knowledge?.length ? career.knowledge.map((s) => s.label).join(', ') : 'None'}</p></section>
        <section><h2 className="font-semibold">Abilities</h2><p>{career.abilities?.length ? career.abilities.map((s) => s.label).join(', ') : 'None'}</p></section>
        <section><h2 className="font-semibold">Interests</h2><p>{career.interests?.length ? career.interests.map((s) => s.label).join(', ') : 'None'}</p></section>
        <section><h2 className="font-semibold">Qualifications</h2><p>{career.qualifications?.length ? career.qualifications.map((s) => s.label).join(', ') : 'None'}</p></section>
        <section><h2 className="font-semibold">Domains</h2><p>{career.domains?.length ? career.domains.map((s) => s.label).join(', ') : 'None'}</p></section>
      </div>
    </div>
  )
}
