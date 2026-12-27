import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../../services/api'

const RIASEC = [
  { key: 'Realistic', desc: 'Hands-on, practical, mechanical' },
  { key: 'Investigative', desc: 'Analytical, scientific, research' },
  { key: 'Artistic', desc: 'Creative, expressive, design' },
  { key: 'Social', desc: 'Helping, teaching, caring' },
  { key: 'Enterprising', desc: 'Leading, persuading, business' },
  { key: 'Conventional', desc: 'Organizing, detail-oriented, data' },
]

const STEPS = ['Education', 'Subjects', 'Interests', 'Skills', 'Abilities', 'Work Styles', 'Review']

export default function Questionnaire() {
  const navigate = useNavigate()
  const [step, setStep] = useState(0)
  const [form, setForm] = useState({
    education_level: '',
    academic_subjects: [],
    interests: [],
    skills: [],
    knowledge: [],
    abilities: [],
    work_styles: [],
    preferred_source: 'ONET',
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [q, setQ] = useState(null)

  useEffect(() => {
    api.get('/questionnaire').then((r) => setQ(r.data)).catch(() => {})
    api.get('/profile').then((r) => {
      const p = r.data
      setForm((f) => ({
        ...f,
        education_level: p.education_level || '',
        academic_subjects: p.academic_subjects || [],
        interests: p.interests || [],
        skills: p.skills || [],
        knowledge: p.knowledge || [],
        abilities: p.abilities || [],
        work_styles: p.work_styles || [],
        preferred_source: p.preferred_source || 'ONET',
      }))
    }).catch(() => {})
  }, [])

  const toggle = (field, val) => {
    setForm((f) => {
      const arr = f[field]
      return { ...f, [field]: arr.includes(val) ? arr.filter((x) => x !== val) : [...arr, val] }
    })
  }

  const submit = async () => {
    setError('')
    setLoading(true)
    try {
      await api.post('/questionnaire/submit', form)
      navigate('/dashboard')
    } catch (e) {
      setError(e.response?.data?.detail || 'Submission failed')
    } finally {
      setLoading(false)
    }
  }

  const next = () => setStep((s) => Math.min(s + 1, STEPS.length - 1))
  const prev = () => setStep((s) => Math.max(s - 1, 0))

  return (
    <div className="max-w-2xl mx-auto mt-8 bg-white p-8 rounded shadow">
      <h1 className="text-2xl font-bold mb-2">Student Questionnaire</h1>
      <div className="mb-6">
        <div className="flex justify-between text-sm text-gray-500 mb-1">
          {STEPS.map((s, i) => (
            <span key={s} className={i === step ? 'text-indigo-600 font-bold' : ''}>{s}</span>
          ))}
        </div>
        <div className="w-full bg-gray-200 h-2 rounded">
          <div className="bg-indigo-600 h-2 rounded" style={{ width: `${((step + 1) / STEPS.length) * 100}%` }} />
        </div>
      </div>

      {step === 0 && (
        <div className="space-y-4">
          <label className="block font-medium">Education Level</label>
          <select className="w-full border p-2 rounded" value={form.education_level} onChange={(e) => setForm({ ...form, education_level: e.target.value })}>
            <option value="">Select...</option>
            {(q?.education_levels || []).map((x) => <option key={x} value={x}>{x}</option>)}
          </select>
          <label className="block font-medium">Preferred Source</label>
          <select className="w-full border p-2 rounded" value={form.preferred_source} onChange={(e) => setForm({ ...form, preferred_source: e.target.value })}>
            {(q?.preferred_sources || []).map((x) => <option key={x} value={x}>{x}</option>)}
          </select>
        </div>
      )}

      {step === 1 && (
        <div className="space-y-2">
          <p className="text-gray-600">Enter academic subjects (comma-separated)</p>
          <input className="w-full border p-2 rounded" value={form.academic_subjects.join(', ')} onChange={(e) => setForm({ ...form, academic_subjects: e.target.value.split(',').map((x) => x.trim()).filter(Boolean) })} />
        </div>
      )}

      {step === 2 && (
        <div className="grid grid-cols-2 gap-3">
          {RIASEC.map((r) => (
            <button key={r.key} type="button" onClick={() => toggle('interests', r.key)} className={`p-3 border rounded text-left ${form.interests.includes(r.key) ? 'bg-indigo-100 border-indigo-600' : ''}`}>
              <div className="font-medium">{r.key}</div>
              <div className="text-xs text-gray-500">{r.desc}</div>
            </button>
          ))}
        </div>
      )}

      {step === 3 && (
        <div className="space-y-2">
          <p className="text-gray-600">Skills (comma-separated)</p>
          <input className="w-full border p-2 rounded" value={form.skills.join(', ')} onChange={(e) => setForm({ ...form, skills: e.target.value.split(',').map((x) => x.trim()).filter(Boolean) })} />
          <p className="text-gray-600">Knowledge (comma-separated)</p>
          <input className="w-full border p-2 rounded" value={form.knowledge.join(', ')} onChange={(e) => setForm({ ...form, knowledge: e.target.value.split(',').map((x) => x.trim()).filter(Boolean) })} />
        </div>
      )}

      {step === 4 && (
        <div className="space-y-2">
          <p className="text-gray-600">Abilities (comma-separated)</p>
          <input className="w-full border p-2 rounded" value={form.abilities.join(', ')} onChange={(e) => setForm({ ...form, abilities: e.target.value.split(',').map((x) => x.trim()).filter(Boolean) })} />
        </div>
      )}

      {step === 5 && (
        <div className="space-y-2">
          <p className="text-gray-600">Work styles (comma-separated)</p>
          <input className="w-full border p-2 rounded" value={form.work_styles.join(', ')} onChange={(e) => setForm({ ...form, work_styles: e.target.value.split(',').map((x) => x.trim()).filter(Boolean) })} />
        </div>
      )}

      {step === 6 && (
        <div className="space-y-2 text-sm">
          <pre className="bg-gray-100 p-4 rounded overflow-auto">{JSON.stringify(form, null, 2)}</pre>
        </div>
      )}

      {error && <div className="text-red-600 mt-4">{error}</div>}

      <div className="flex justify-between mt-6">
        <button onClick={prev} disabled={step === 0} className="px-4 py-2 border rounded disabled:opacity-50">Previous</button>
        {step < STEPS.length - 1 ? (
          <button onClick={next} className="px-4 py-2 bg-indigo-600 text-white rounded">Next</button>
        ) : (
          <button onClick={submit} disabled={loading} className="px-4 py-2 bg-green-600 text-white rounded">{loading ? 'Submitting...' : 'Submit'}</button>
        )}
      </div>
    </div>
  )
}
