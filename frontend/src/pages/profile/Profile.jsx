import { useEffect, useState } from 'react'
import api from '../../services/api'

export default function Profile() {
  const [profile, setProfile] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/profile').then((r) => setProfile(r.data)).finally(() => setLoading(false))
  }, [])

  if (loading) return <div>Loading...</div>
  if (!profile) return <div>No profile</div>

  return (
    <div className="bg-white p-6 rounded shadow">
      <h1 className="text-2xl font-bold mb-4">My Profile</h1>
      <pre className="bg-gray-100 p-4 rounded overflow-auto">{JSON.stringify(profile, null, 2)}</pre>
    </div>
  )
}
