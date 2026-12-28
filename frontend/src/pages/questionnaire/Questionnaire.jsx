import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../../services/api'
import { formatApiError } from '../../utils/errorFormatter'
import Button from '../../components/ui/Button'
import Card from '../../components/ui/Card'
import Chip from '../../components/ui/Chip'
import SearchableMultiSelect from '../../components/ui/SearchableMultiSelect'
import CardSelect from '../../components/ui/CardSelect'
import StepProgress from '../../components/ui/StepProgress'
import FieldError from '../../components/common/FieldError'

const STEPS = [
  { key: 'intro', label: 'Welcome' },
  { key: 'education', label: 'Education' },
  { key: 'subjects', label: 'Subjects' },
  { key: 'interests', label: 'Interests' },
  { key: 'skills', label: 'Skills' },
  { key: 'knowledge', label: 'Knowledge' },
  { key: 'abilities', label: 'Abilities' },
  { key: 'work', label: 'Work style' },
  { key: 'review', label: 'Review' },
  { key: 'success', label: 'Done' },
]

const INTEREST_OPTIONS = [
  { key: 'Technology and computers', label: 'Technology and computers', desc: 'Building software, hardware, and digital systems' },
  { key: 'Science and research', label: 'Science and research', desc: 'Investigating, experimenting, and discovering' },
  { key: 'Business and entrepreneurship', label: 'Business and entrepreneurship', desc: 'Starting ventures, leading organizations, selling' },
  { key: 'Art and design', label: 'Art and design', desc: 'Creating visual, musical, or written works' },
  { key: 'Healthcare and helping people', label: 'Healthcare and helping people', desc: 'Caring for others, medicine, wellness' },
  { key: 'Teaching and education', label: 'Teaching and education', desc: 'Sharing knowledge, mentoring, training' },
  { key: 'Engineering and construction', label: 'Engineering and construction', desc: 'Designing and building structures and systems' },
  { key: 'Communication and media', label: 'Communication and media', desc: 'Writing, speaking, broadcasting, publishing' },
  { key: 'Environment and nature', label: 'Environment and nature', desc: 'Working outdoors, conservation, sustainability' },
  { key: 'Law and public service', label: 'Law and public service', desc: 'Legal work, government, community service' },
]

const ABILITY_OPTIONS = [
  { key: 'Understanding complex ideas', label: 'Understanding complex ideas' },
  { key: 'Working with numbers', label: 'Working with numbers' },
  { key: 'Visualizing designs', label: 'Visualizing designs' },
  { key: 'Recognizing patterns', label: 'Recognizing patterns' },
  { key: 'Explaining ideas', label: 'Explaining ideas' },
  { key: 'Working with your hands', label: 'Working with your hands' },
  { key: 'Organizing information', label: 'Organizing information' },
]

const EDUCATION_LEVELS = [
  'High School',
  'Associate',
  'Bachelor',
  'Master',
  'Doctorate',
]

const WORK_PREF_QUESTIONS = [
  {
    id: 'work_environment',
    question: 'Do you prefer working with people, information, technology, or practical tasks?',
    options: [
      'Working with people',
      'Working with information',
      'Working with technology',
      'Practical hands-on tasks',
    ],
  },
  {
    id: 'work_style',
    question: 'Do you prefer independent work or teamwork?',
    options: ['Working independently', 'Working in a team', 'A mix of both'],
  },
  {
    id: 'work_type',
    question: 'Do you enjoy creative tasks, analytical tasks, or practical problem-solving?',
    options: ['Creative tasks', 'Analytical tasks', 'Practical problem-solving'],
  },
  {
    id: 'work_structure',
    question: 'Would you prefer a structured environment or a flexible one?',
    options: ['Structured environment', 'Flexible environment', 'Either'],
  },
]

export default function Questionnaire() {
  const navigate = useNavigate()
  const [stepIndex, setStepIndex] = useState(0)
  const [form, setForm] = useState({
    education_level: '',
    academic_subjects: [],
    interests: [],
    skills: [],
    knowledge: [],
    abilities: [],
    work_styles: [],
  })
  const [skillInput, setSkillInput] = useState('')
  const [knowledgeInput, setKnowledgeInput] = useState('')
  const [abilityInput, setAbilityInput] = useState('')
  const [workAnswers, setWorkAnswers] = useState({})
  const [fieldErrors, setFieldErrors] = useState({})
  const [loading, setLoading] = useState(false)
  const step = STEPS[stepIndex]
  const isLastStep = stepIndex === STEPS.length - 1

  useEffect(() => {
    api.get('/profile')
      .then((r) => {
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
        }))
        const ws = p.work_styles || []
        setWorkAnswers({
          work_environment: ws.find((w) => w.includes('people') || w.includes('information') || w.includes('technology') || w.includes('Practical')) || '',
          work_style: ws.find((w) => w.includes('independent') || w.includes('team') || w.includes('mix')) || '',
          work_type: ws.find((w) => w.includes('Creative') || w.includes('Analytical') || w.includes('Practical')) || '',
          work_structure: ws.find((w) => w.includes('Structured') || w.includes('Flexible') || w.includes('Either')) || '',
        })
      })
      .catch(() => {})
  }, [])

  const addChip = (field, input, setInput) => {
    const trimmed = input.trim()
    if (!trimmed || form[field].includes(trimmed)) {
      setInput('')
      return
    }
    setForm({ ...form, [field]: [...form[field], trimmed] })
    setInput('')
  }

  const removeChip = (field, val) => {
    setForm({ ...form, [field]: form[field].filter((x) => x !== val) })
  }

  const handleWorkAnswer = (questionId, answer) => {
    setWorkAnswers({ ...workAnswers, [questionId]: answer })
  }

  const validateStep = () => {
    const errs = {}
    const key = step.key

    if (key === 'education' && !form.education_level) {
      errs.education_level = 'Please select your education level.'
    }
    if (key === 'subjects' && form.academic_subjects.length === 0) {
      errs.academic_subjects = 'Please select at least one subject.'
    }
    if (key === 'interests' && form.interests.length === 0) {
      errs.interests = 'Please select at least one interest.'
    }
    if (key === 'skills' && form.skills.length === 0) {
      errs.skills = 'Please add at least one skill.'
    }

    setFieldErrors(errs)
    return Object.keys(errs).length === 0
  }

  const next = () => {
    if (!validateStep()) return
    if (stepIndex === STEPS.length - 1) return
    setStepIndex((i) => i + 1)
  }

  const prev = () => {
    if (stepIndex === 0) return
    setStepIndex((i) => i - 1)
  }

  const submit = async () => {
    setFieldErrors({})

    const workStyles = Object.values(workAnswers).filter(Boolean)
    const payload = {
      ...form,
      work_styles: workStyles,
    }

    if (!payload.education_level) {
      setFieldErrors({ education_level: 'Please select your education level.' })
      return
    }
    if (payload.interests.length === 0) {
      setFieldErrors({ interests: 'Please select at least one interest.' })
      return
    }

    setLoading(true)
    try {
      await api.post('/questionnaire/submit', payload)
      setStepIndex(STEPS.length - 1)
    } catch (err) {
      const { fieldErrors: backendFieldErrors } = formatApiError(err)
      if (backendFieldErrors && Object.keys(backendFieldErrors).length > 0) {
        setFieldErrors(backendFieldErrors)
      }
    } finally {
      setLoading(false)
    }
  }

  // Intro screen
  if (step.key === 'intro') {
    return (
      <div className="max-w-2xl mx-auto mt-8">
        <Card>
          <div className="text-center py-12">
            <div className="w-16 h-16 rounded-full bg-teal-light flex items-center justify-center mx-auto mb-6">
              <svg className="w-8 h-8 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <h1 className="text-3xl font-bold text-text-main mb-4">Discover your career path</h1>
            <p className="text-text-secondary text-lg mb-8 max-w-lg mx-auto leading-relaxed">
              We'll ask you about your education, subjects, interests, skills, knowledge, and abilities.
              Based on your answers, we'll suggest careers that could be a great fit for you.
            </p>
            <div className="bg-teal-bg rounded-xl p-6 mb-8 border border-border">
              <h3 className="font-bold text-text-main mb-2">What to expect:</h3>
              <ul className="text-text-secondary text-sm space-y-2 text-left">
                <li>• About 8 quick questions</li>
                <li>• No right or wrong answers</li>
                <li>• Choose what feels true for you</li>
                <li>• Get personalized career matches at the end</li>
                <li>• Explore pathways to reach your target career</li>
              </ul>
            </div>
            <Button
              variant="primary"
              className="w-full py-3 text-lg"
              onClick={() => setStepIndex(1)}
            >
              Start discovery
            </Button>
          </div>
        </Card>
      </div>
    )
  }

  // Success screen
  if (step.key === 'success') {
    return (
      <div className="max-w-2xl mx-auto mt-8">
        <Card>
          <div className="text-center py-12">
            <div className="w-16 h-16 rounded-full bg-teal-light flex items-center justify-center mx-auto mb-6">
              <svg className="w-8 h-8 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" />
              </svg>
            </div>
            <h1 className="text-3xl font-bold text-text-main mb-4">You're all set!</h1>
            <p className="text-text-secondary text-lg mb-8 max-w-lg mx-auto leading-relaxed">
              Your profile is complete. We've saved your answers and can now show you careers
              that match your interests, skills, and education.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button
                variant="primary"
                className="px-8 py-3 text-lg"
                onClick={() => navigate('/recommendations')}
              >
                View my career recommendations
              </Button>
              <Button
                variant="secondary"
                className="px-8 py-3 text-lg"
                onClick={() => navigate('/dashboard')}
              >
                Go to dashboard
              </Button>
            </div>
          </div>
        </Card>
      </div>
    )
  }

  const stepContent = () => {
    switch (step.key) {
      case 'education': {
        return (
          <Card>
            <div className="space-y-6">
              <p className="text-text-secondary">
                What is your current or highest education level? This helps us match you with
                careers that align with your educational background.
              </p>
              <select
                className="w-full px-4 py-3 rounded-xl border border-border focus:outline-none focus:ring-2 focus:ring-teal-accent focus:border-teal-primary text-text-main bg-white"
                value={form.education_level}
                onChange={(e) => setForm({ ...form, education_level: e.target.value })}
              >
                <option value="">Select your education level</option>
                {EDUCATION_LEVELS.map((l) => (
                  <option key={l} value={l}>{l}</option>
                ))}
              </select>
              <FieldError message={fieldErrors.education_level} />
            </div>
          </Card>
        )
      }
      case 'subjects': {
        return (
          <Card>
            <div className="space-y-6">
              <p className="text-text-secondary">
                What academic subjects have you studied or are currently studying?
                You can type a subject and press Enter or comma to add it.
              </p>
              <SearchableMultiSelect
                label="Academic subjects"
                suggestions={[]}
                value={form.academic_subjects}
                onChange={(v) => setForm({ ...form, academic_subjects: v })}
                helper="Examples: Mathematics, Biology, History, Computer Science, English"
                error={fieldErrors.academic_subjects}
              />
              <p className="text-xs text-text-secondary">
                Tip: Type the full subject name (e.g. "Computer Science") — it will stay as one subject.
              </p>
            </div>
          </Card>
        )
      }
      case 'interests': {
        return (
          <Card>
            <div className="space-y-6">
              <p className="text-text-secondary">
                Which areas interest you most? Select all that apply.
              </p>
              <CardSelect
                label="Your interests"
                options={INTEREST_OPTIONS}
                value={form.interests}
                onChange={(v) => setForm({ ...form, interests: v })}
                helper="Choose topics you enjoy learning or working with"
                error={fieldErrors.interests}
              />
            </div>
          </Card>
        )
      }
      case 'skills': {
        return (
          <Card>
            <div className="space-y-6">
              <p className="text-text-secondary">
                Skills are things you can do or have learned to do.
                Select from suggestions or type your own and press Enter.
              </p>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-text-main mb-2">Your skills</label>
                  <div className="flex flex-wrap gap-2">
                    {form.skills.map((s) => (
                      <Chip key={s} label={s} selected onRemove={() => removeChip('skills', s)} />
                    ))}
                    <input
                      type="text"
                      value={skillInput}
                      onChange={(e) => setSkillInput(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') {
                          e.preventDefault()
                          addChip('skills', skillInput, setSkillInput)
                        }
                      }}
                      placeholder="Type a skill and press Enter..."
                      className="px-4 py-2 rounded-xl border border-border focus:outline-none focus:ring-2 focus:ring-teal-accent text-text-main bg-white min-w-[150px]"
                      autoComplete="off"
                    />
                  </div>
                </div>
                <FieldError message={fieldErrors.skills} />
              </div>
              <p className="text-xs text-text-secondary">
                Examples: Communication, Problem-solving, Programming, Writing, Leadership,
                Teamwork, Creativity, Research, Critical thinking, Time management
              </p>
            </div>
          </Card>
        )
      }
      case 'knowledge': {
        return (
          <Card>
            <div className="space-y-6">
              <p className="text-text-secondary">
                Knowledge means subjects or areas you understand or have studied.
                For example: biology, mathematics, economics, or computer science.
              </p>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-text-main mb-2">Areas of knowledge</label>
                  <div className="flex flex-wrap gap-2">
                    {form.knowledge.map((s) => (
                      <Chip key={s} label={s} selected onRemove={() => removeChip('knowledge', s)} />
                    ))}
                    <input
                      type="text"
                      value={knowledgeInput}
                      onChange={(e) => setKnowledgeInput(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') {
                          e.preventDefault()
                          addChip('knowledge', knowledgeInput, setKnowledgeInput)
                        }
                      }}
                      placeholder="Type a subject and press Enter..."
                      className="px-4 py-2 rounded-xl border border-border focus:outline-none focus:ring-2 focus:ring-teal-accent text-text-main bg-white min-w-[150px]"
                      autoComplete="off"
                    />
                  </div>
                </div>
              </div>
              <p className="text-xs text-text-secondary">
                This is different from skills — knowledge is what you know, skills are what you can do.
              </p>
            </div>
          </Card>
        )
      }
      case 'abilities': {
        return (
          <Card>
            <div className="space-y-6">
              <p className="text-text-secondary">
                Abilities are things you are naturally good at or find easier to do.
                Select all that describe you, or type your own.
              </p>
              <div className="space-y-4">
                <CardSelect
                  label="Your abilities"
                  options={ABILITY_OPTIONS}
                  value={form.abilities}
                  onChange={(v) => setForm({ ...form, abilities: v })}
                  helper="Choose natural strengths you have"
                />
                <div className="pt-4">
                  <label className="block text-sm font-semibold text-text-main mb-2">Or add your own</label>
                  <div className="flex flex-wrap gap-2">
                    {form.abilities.filter((a) => !ABILITY_OPTIONS.map((o) => o.key).includes(a)).map((a) => (
                      <Chip key={a} label={a} selected onRemove={() => removeChip('abilities', a)} />
                    ))}
                    <input
                      type="text"
                      value={abilityInput}
                      onChange={(e) => setAbilityInput(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') {
                          e.preventDefault()
                          addChip('abilities', abilityInput, setAbilityInput)
                        }
                      }}
                      placeholder="Type an ability and press Enter..."
                      className="px-4 py-2 rounded-xl border border-border focus:outline-none focus:ring-2 focus:ring-teal-accent text-text-main bg-white min-w-[150px]"
                      autoComplete="off"
                    />
                  </div>
                </div>
              </div>
            </div>
          </Card>
        )
      }
      case 'work': {
        return (
          <Card>
            <div className="space-y-6">
              <p className="text-text-secondary">
                Tell us about how you like to work. This helps us find careers
                where you'll thrive.
              </p>
              {WORK_PREF_QUESTIONS.map((q) => (
                <div key={q.id} className="space-y-3">
                  <p className="font-semibold text-text-main">{q.question}</p>
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    {q.options.map((opt) => {
                      const selected = workAnswers[q.id] === opt
                      return (
                        <button
                          key={opt}
                          type="button"
                          onClick={() => handleWorkAnswer(q.id, opt)}
                          className={`p-4 rounded-xl border transition-all text-left ${
                            selected
                              ? "bg-teal-primary border-teal-primary text-white"
                              : "bg-white border-border text-text-main hover:border-teal-accent hover:bg-teal-bg"
                          }`}
                        >
                          {opt}
                        </button>
                      )
                    })}
                  </div>
                </div>
              ))}
            </div>
          </Card>
        )
      }
      case 'review': {
        const workStyles = Object.values(workAnswers).filter(Boolean)
        return (
          <Card>
            <div className="space-y-6">
              <p className="text-text-secondary">
                Review your answers before submitting. You can edit any section.
              </p>
              <div className="space-y-4">
                <ReviewSection
                  title="Education"
                  value={form.education_level || 'Not selected'}
                  onEdit={() => setStepIndex(1)}
                />
                <ReviewSection
                  title="Subjects"
                  value={form.academic_subjects.length ? form.academic_subjects.join(', ') : 'Not specified'}
                  onEdit={() => setStepIndex(2)}
                />
                <ReviewSection
                  title="Interests"
                  value={form.interests.length ? form.interests.join(', ') : 'Not specified'}
                  onEdit={() => setStepIndex(3)}
                />
                <ReviewSection
                  title="Skills"
                  value={form.skills.length ? form.skills.join(', ') : 'Not specified'}
                  onEdit={() => setStepIndex(4)}
                />
                <ReviewSection
                  title="Knowledge"
                  value={form.knowledge.length ? form.knowledge.join(', ') : 'Not specified'}
                  onEdit={() => setStepIndex(5)}
                />
                <ReviewSection
                  title="Abilities"
                  value={form.abilities.length ? form.abilities.join(', ') : 'Not specified'}
                  onEdit={() => setStepIndex(6)}
                />
                <ReviewSection
                  title="Work preferences"
                  value={workStyles.length ? workStyles.join(', ') : 'Not specified'}
                  onEdit={() => setStepIndex(7)}
                />
              </div>
              <div className="pt-6 border-t border-border">
                <Button
                  variant="primary"
                  className="w-full py-3"
                  disabled={loading}
                  onClick={submit}
                >
                  {loading ? 'Submitting...' : 'Complete discovery'}
                </Button>
              </div>
            </div>
          </Card>
        )
      }
      default:
        return null
    }
  }

  return (
    <div className="max-w-2xl mx-auto mt-4">
      <StepProgress
        currentStep={stepIndex}
        totalSteps={STEPS.length}
        labels={STEPS.map((s) => s.label)}
      />
      {stepContent()}
      <div className="mt-8 flex justify-between">
        {!isLastStep && step.key !== 'intro' && (
          <Button variant="secondary" onClick={prev} disabled={loading}>
            Back
          </Button>
        )}
        {step.key === 'intro' ? null : (
          <>
            {!isLastStep && (
              <Button variant="primary" onClick={next} disabled={loading} className="px-8">
                {step.key === 'review' ? 'Complete discovery' : 'Next'}
              </Button>
            )}
          </>
        )}
      </div>
    </div>
  )
}

function ReviewSection({ title, value, onEdit }) {
  return (
    <div className="flex items-start justify-between gap-4 p-4 rounded-xl bg-teal-bg border border-border">
      <div>
        <p className="text-xs font-semibold text-text-secondary uppercase tracking-wide">{title}</p>
        <p className="text-text-main mt-1">{value}</p>
      </div>
      <button
        onClick={onEdit}
        className="text-xs text-teal-primary hover:text-teal-accent underline"
      >
        Edit
      </button>
    </div>
  )
}
