import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../services/api'
import { formatApiError } from '../../utils/errorFormatter'
import Card from '../../components/ui/Card'
import Button from '../../components/ui/Button'
import Chip from '../../components/ui/Chip'
import LoadingState from '../../components/ui/LoadingState'

export default function Profile() {
  const [profile, setProfile] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/profile')
      .then((r) => setProfile(r.data))
      .catch((err) => {
        const { message } = formatApiError(err)
        setError(message || 'Failed to load profile')
      })
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingState message="Loading your profile..." />

  if (error) {
    return (
      <div className="max-w-2xl mx-auto py-12 text-center">
        <div className="p-6 bg-red-50 border border-red-100 rounded-xl text-red-700 inline-block">
          <p>{error}</p>
          <Button variant="primary" onClick={() => window.location.reload()} className="mt-4">Reload</Button>
        </div>
      </div>
    )
  }

  const hasData = profile &&
    (profile.education_level || profile.academic_subjects?.length > 0 || profile.interests?.length > 0 ||
     profile.skills?.length > 0 || profile.knowledge?.length > 0 || profile.abilities?.length > 0)

  if (!profile || !hasData) {
    return (
      <div className="max-w-2xl mx-auto py-12">
        <Card>
          <div className="text-center py-12">
            <svg className="w-16 h-16 text-teal-light mx-auto mb-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            <h2 className="text-xl font-bold text-text-main mb-2">No profile yet</h2>
            <p className="text-text-secondary mb-6">
              Complete the career discovery questionnaire to build your profile.
            </p>
            <Button variant="primary" onClick={() => { window.location.href = '/questionnaire' }}>
              Start questionnaire
            </Button>
          </div>
        </Card>
      </div>
    )
  }

  const renderSection = (title, items, icon) => {
    const list = Array.isArray(items) ? items : []
    if (list.length === 0) return null
    return (
      <div key={title} className="mb-6">
        <div className="flex items-center gap-2 mb-3">
          {icon}
          <h3 className="font-bold text-text-main">{title}</h3>
        </div>
        <div className="flex flex-wrap gap-2">
          {list.map((item) => {
            const label = typeof item === 'string'
              ? item
              : (item && (item.label ?? item.key ?? String(item)));
            const itemKey = typeof item === 'string' ? item : (item && (item.key ?? label));
            return <Chip key={itemKey} label={label} />;
          })}
        </div>
      </div>
    )
  }

  const icons = {
    education: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
      </svg>
    ),
    subjects: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
      </svg>
    ),
    interests: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.384-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
      </svg>
    ),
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
    work: (
      <svg className="w-5 h-5 text-teal-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
      </svg>
    ),
  }

  return (
    <div className="max-w-3xl mx-auto py-8">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-2xl font-bold text-text-main mb-2">My Profile</h1>
          <p className="text-text-secondary">Your career discovery profile and saved preferences</p>
        </div>
        <Link to="/questionnaire" className="text-sm text-teal-primary hover:underline flex items-center gap-1">
          Edit profile →
        </Link>
      </div>

      <div className="space-y-6">
        {renderSection('Education Level', profile.education_level ? [profile.education_level] : null, icons.education)}
        {renderSection('Academic Subjects', profile.academic_subjects, icons.subjects)}
        {renderSection('Interests', profile.interests, icons.interests)}
        {renderSection('Skills', profile.skills, icons.skills)}
        {renderSection('Knowledge', profile.knowledge, icons.knowledge)}
        {renderSection('Abilities', profile.abilities, icons.abilities)}
        {renderSection('Work Preferences', profile.work_styles, icons.work)}
      </div>
    </div>
  )
}
