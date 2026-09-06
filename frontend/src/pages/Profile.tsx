import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { generateDefaultAvatar } from '../lib/avatar'
import Modal from '../components/Modal'
import {
  getMe,
  updateProfile,
  changePassword,
  changeEmail,
  deleteAccount,
  type UserOut,
  type WorkExperienceItem,
  type EducationItem,
} from '../lib/api'
import { IconGithub, IconLinkedIn, IconX, IconWebsite } from '../components/icons'

export default function Profile() {
  const { logout } = useAuth()
  const navigate = useNavigate()

  const [user, setUser] = useState<UserOut | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const [editingGeneral, setEditingGeneral] = useState(false)
  const [form, setForm] = useState<Partial<UserOut>>({})

  const [showPasswordModal, setShowPasswordModal] = useState(false)
  const [showEmailModal, setShowEmailModal] = useState(false)
  const [showDeleteModal, setShowDeleteModal] = useState(false)

  const [newSkill, setNewSkill] = useState('')

  useEffect(() => {
    getMe()
      .then((u) => {
        setUser(u)
        setForm(u)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load profile'))
      .finally(() => setLoading(false))
  }, [])

  function startEditGeneral() {
    setForm(user ?? {})
    setEditingGeneral(true)
  }

  async function saveGeneral() {
    if (!user) return
    try {
      const updated = await updateProfile({
        full_name: form.full_name ?? undefined,
        date_of_birth: form.date_of_birth ?? undefined,
        gender: form.gender ?? undefined,
        github_url: form.github_url ?? undefined,
        linkedin_url: form.linkedin_url ?? undefined,
        x_url: form.x_url ?? undefined,
        website_url: form.website_url ?? undefined,
      })
      setUser(updated)
      setEditingGeneral(false)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save')
    }
  }

  async function handleAvatarFile(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file || !user) return
    const reader = new FileReader()
    reader.onload = async () => {
      try {
        const updated = await updateProfile({ avatar_data: reader.result as string })
        setUser(updated)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to update avatar')
      }
    }
    reader.readAsDataURL(file)
  }

  async function handleRandomAvatar() {
    if (!user) return
    const avatar = generateDefaultAvatar(user.full_name, user.email)
    try {
      const updated = await updateProfile({ avatar_data: avatar })
      setUser(updated)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update avatar')
    }
  }

  async function saveWorkExperience(items: WorkExperienceItem[]) {
    if (!user) return
    const updated = await updateProfile({ work_experience: items })
    setUser(updated)
  }

  async function saveEducation(items: EducationItem[]) {
    if (!user) return
    const updated = await updateProfile({ education: items })
    setUser(updated)
  }

  async function saveSkills(skills: string[]) {
    if (!user) return
    const updated = await updateProfile({ skills })
    setUser(updated)
  }

  function addSkill() {
    if (!newSkill.trim() || !user) return
    const updated = [...(user.skills ?? []), newSkill.trim()]
    saveSkills(updated)
    setNewSkill('')
  }

  function removeSkill(skill: string) {
    if (!user) return
    saveSkills((user.skills ?? []).filter((s) => s !== skill))
  }

  function addWorkRow() {
    if (!user) return
    saveWorkExperience([...(user.work_experience ?? []), { title: '', company: '', start: '', end: '' }])
  }

  function addEducationRow() {
    if (!user) return
    saveEducation([...(user.education ?? []), { school: '', degree: '', start: '', end: '' }])
  }

  function handleLogout() {
    logout()
    navigate('/login')
  }

  if (loading) {
    return <div className="p-8 font-sans text-ink/60 dark:text-paper/60">Loading...</div>
  }

  if (!user) {
    return <div className="p-8 font-sans text-signal-contradicted">{error ?? 'Failed to load'}</div>
  }

  const inputClass =
    'w-full px-3 py-2 rounded-lg border border-ink/15 dark:border-paper/15 bg-paper dark:bg-ink text-ink dark:text-paper font-sans text-sm focus:outline-none focus:border-accent transition-colors'

  return (
    <div className="p-8 max-w-2xl pb-24">
      <h1 className="font-sans text-2xl font-medium text-ink dark:text-paper">Profile</h1>

      {error && <p className="font-sans text-sm text-signal-contradicted mt-3">{error}</p>}

      {/* --- General --- */}
      <div className="mt-8 pt-2">
        <div className="flex items-center justify-between mb-5">
          <h2 className="font-sans text-lg font-medium text-ink dark:text-paper">General</h2>
          {!editingGeneral ? (
            <button
              onClick={startEditGeneral}
              className="font-sans text-xs text-accent hover:underline"
            >
              Edit
            </button>
          ) : (
            <div className="flex gap-3">
              <button onClick={() => setEditingGeneral(false)} className="font-sans text-xs text-ink/50 dark:text-paper/50 hover:underline">
                Cancel
              </button>
              <button onClick={saveGeneral} className="font-sans text-xs text-accent hover:underline">
                Save
              </button>
            </div>
          )}
        </div>

        <div className="flex items-center gap-4 mb-6">
          <img
            src={user.avatar_data ?? generateDefaultAvatar(user.full_name, user.email)}
            alt="avatar"
            className="w-16 h-16 rounded-full object-cover border border-ink/10 dark:border-paper/10"
          />
          <div className="flex flex-col gap-1.5">
            <button
              onClick={() => fileInputRef.current?.click()}
              className="font-sans text-xs text-accent hover:underline text-left"
            >
              Upload photo
            </button>
            <button
              onClick={handleRandomAvatar}
              className="font-sans text-xs text-ink/50 dark:text-paper/50 hover:underline text-left"
            >
              Use a generated avatar
            </button>
            <input ref={fileInputRef} type="file" accept="image/*" className="hidden" onChange={handleAvatarFile} />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block font-sans text-xs text-ink/50 dark:text-paper/50 mb-1">Name</label>
            {editingGeneral ? (
              <input
                className={inputClass}
                value={form.full_name ?? ''}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              />
            ) : (
              <div className="font-sans text-sm text-ink dark:text-paper">{user.full_name || '—'}</div>
            )}
          </div>

          <div>
            <label className="block font-sans text-xs text-ink/50 dark:text-paper/50 mb-1">Date of birth</label>
            {editingGeneral ? (
              <input
                type="date"
                className={inputClass}
                value={form.date_of_birth ?? ''}
                onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })}
              />
            ) : (
              <div className="font-sans text-sm text-ink dark:text-paper">{user.date_of_birth || '—'}</div>
            )}
          </div>

          <div>
            <label className="block font-sans text-xs text-ink/50 dark:text-paper/50 mb-1">Gender</label>
            {editingGeneral ? (
              <select
                className={inputClass}
                value={form.gender ?? ''}
                onChange={(e) => setForm({ ...form, gender: e.target.value })}
              >
                <option value="" className="bg-paper dark:bg-ink text-ink dark:text-paper">Prefer not to say</option>
                <option value="Female" className="bg-paper dark:bg-ink text-ink dark:text-paper">Female</option>
                <option value="Male" className="bg-paper dark:bg-ink text-ink dark:text-paper">Male</option>
                <option value="Non-binary" className="bg-paper dark:bg-ink text-ink dark:text-paper">Non-binary</option>
                <option value="Other" className="bg-paper dark:bg-ink text-ink dark:text-paper">Other</option>
              </select>
            ) : (
              <div className="font-sans text-sm text-ink dark:text-paper">{user.gender || '—'}</div>
            )}
          </div>

          <div>
            <label className="block font-sans text-xs text-ink/50 dark:text-paper/50 mb-1">Email</label>
            <div className="flex items-center gap-2">
              <div className="font-sans text-sm text-ink dark:text-paper truncate">{user.email}</div>
              <button
                onClick={() => setShowEmailModal(true)}
                className="font-sans text-xs text-accent hover:underline shrink-0"
              >
                Change
              </button>
            </div>
          </div>
        </div>

        <div className="mt-4">
          <div className="flex items-center justify-between">
            <label className="block font-sans text-xs text-ink/50 dark:text-paper/50 mb-1">Password</label>
            <button
              onClick={() => setShowPasswordModal(true)}
              className="font-sans text-xs text-accent hover:underline"
            >
              Change
            </button>
          </div>
          <div className="font-sans text-sm text-ink dark:text-paper">••••••••</div>
        </div>

        <div className="mt-6 flex flex-col gap-3">
          {[
            { key: 'github_url' as const, icon: <IconGithub className="w-4 h-4" />, placeholder: 'GitHub URL' },
            { key: 'linkedin_url' as const, icon: <IconLinkedIn className="w-4 h-4" />, placeholder: 'LinkedIn URL' },
            { key: 'x_url' as const, icon: <IconX className="w-4 h-4" />, placeholder: 'X (Twitter) URL' },
            { key: 'website_url' as const, icon: <IconWebsite className="w-4 h-4" />, placeholder: 'Website URL' },
          ].map(({ key, icon, placeholder }) => (
            <div key={key} className="flex items-center gap-3">
              <span className="text-ink/50 dark:text-paper/50 shrink-0">{icon}</span>
              {editingGeneral ? (
                <input
                  className={inputClass}
                  placeholder={placeholder}
                  value={form[key] ?? ''}
                  onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                />
              ) : user[key] ? (
                <a
                  href={user[key]!}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="font-sans text-sm text-accent hover:underline truncate"
                >
                  {user[key]}
                </a>
              ) : (
                <span className="font-sans text-sm text-ink/30 dark:text-paper/30">Not added</span>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* --- Experience --- */}
      <div className="mt-10 pt-8 border-t border-ink/10 dark:border-paper/10">
        <h2 className="font-sans text-lg font-medium text-ink dark:text-paper mb-5">Experience</h2>

        <div className="mb-6">
          <div className="flex items-center justify-between mb-3">
            <span className="font-sans text-sm font-medium text-ink/70 dark:text-paper/70">Work</span>
            <button onClick={addWorkRow} className="font-sans text-xs text-accent hover:underline">
              + Add
            </button>
          </div>
          <div className="flex flex-col gap-3">
            {(user.work_experience ?? []).map((job, i) => (
              <div key={i} className="grid grid-cols-2 gap-2 rounded-lg border border-ink/10 dark:border-paper/10 p-3">
                <input
                  className={inputClass}
                  placeholder="Title"
                  value={job.title}
                  onChange={(e) => {
                    const items = [...(user.work_experience ?? [])]
                    items[i] = { ...items[i], title: e.target.value }
                    saveWorkExperience(items)
                  }}
                />
                <input
                  className={inputClass}
                  placeholder="Company"
                  value={job.company}
                  onChange={(e) => {
                    const items = [...(user.work_experience ?? [])]
                    items[i] = { ...items[i], company: e.target.value }
                    saveWorkExperience(items)
                  }}
                />
                <button
                  onClick={() => saveWorkExperience((user.work_experience ?? []).filter((_, idx) => idx !== i))}
                  className="col-span-2 font-sans text-xs text-signal-contradicted hover:underline text-left mt-1"
                >
                  Remove
                </button>
              </div>
            ))}
            {(!user.work_experience || user.work_experience.length === 0) && (
              <p className="font-sans text-xs text-ink/40 dark:text-paper/40">No work experience added yet.</p>
            )}
          </div>
        </div>

        <div className="mb-6">
          <div className="flex items-center justify-between mb-3">
            <span className="font-sans text-sm font-medium text-ink/70 dark:text-paper/70">School</span>
            <button onClick={addEducationRow} className="font-sans text-xs text-accent hover:underline">
              + Add
            </button>
          </div>
          <div className="flex flex-col gap-3">
            {(user.education ?? []).map((ed, i) => (
              <div key={i} className="grid grid-cols-2 gap-2 rounded-lg border border-ink/10 dark:border-paper/10 p-3">
                <input
                  className={inputClass}
                  placeholder="School"
                  value={ed.school}
                  onChange={(e) => {
                    const items = [...(user.education ?? [])]
                    items[i] = { ...items[i], school: e.target.value }
                    saveEducation(items)
                  }}
                />
                <input
                  className={inputClass}
                  placeholder="Degree"
                  value={ed.degree ?? ''}
                  onChange={(e) => {
                    const items = [...(user.education ?? [])]
                    items[i] = { ...items[i], degree: e.target.value }
                    saveEducation(items)
                  }}
                />
                <button
                  onClick={() => saveEducation((user.education ?? []).filter((_, idx) => idx !== i))}
                  className="col-span-2 font-sans text-xs text-signal-contradicted hover:underline text-left mt-1"
                >
                  Remove
                </button>
              </div>
            ))}
            {(!user.education || user.education.length === 0) && (
              <p className="font-sans text-xs text-ink/40 dark:text-paper/40">No education added yet.</p>
            )}
          </div>
        </div>

        <div>
          <span className="font-sans text-sm font-medium text-ink/70 dark:text-paper/70">Skills</span>
          <div className="flex flex-wrap gap-2 mt-3">
            {(user.skills ?? []).map((skill) => (
              <span
                key={skill}
                className="flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-accent/10 text-accent font-sans text-xs"
              >
                {skill}
                <button onClick={() => removeSkill(skill)} className="hover:opacity-60">
                  ✕
                </button>
              </span>
            ))}
          </div>
          <div className="flex gap-2 mt-3">
            <input
              className={inputClass}
              placeholder="Add a skill"
              value={newSkill}
              onChange={(e) => setNewSkill(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && addSkill()}
            />
            <button
              onClick={addSkill}
              className="px-4 py-2 rounded-lg bg-accent text-white font-sans text-sm font-medium hover:opacity-90 transition-opacity shrink-0"
            >
              Add
            </button>
          </div>
        </div>
      </div>

      {/* --- Account actions --- */}
      <div className="mt-10 pt-8 border-t border-ink/10 dark:border-paper/10 flex gap-4">
        <button
          onClick={handleLogout}
          className="px-4 py-2 rounded-lg border border-ink/15 dark:border-paper/15 text-ink dark:text-paper font-sans text-sm hover:bg-ink/5 dark:hover:bg-paper/5 transition-colors"
        >
          Log out
        </button>
        <button
          onClick={() => setShowDeleteModal(true)}
          className="px-4 py-2 rounded-lg border border-signal-contradicted/30 text-signal-contradicted font-sans text-sm hover:bg-signal-contradicted/5 transition-colors"
        >
          Delete account
        </button>
      </div>

      {showPasswordModal && (
        <PasswordModal onClose={() => setShowPasswordModal(false)} />
      )}
      {showEmailModal && (
        <EmailModal
          onClose={() => setShowEmailModal(false)}
          onSuccess={(u) => {
            setUser(u)
            setShowEmailModal(false)
          }}
        />
      )}
      {showDeleteModal && (
        <DeleteModal
          onClose={() => setShowDeleteModal(false)}
          onDeleted={() => {
            logout()
            navigate('/login')
          }}
        />
      )}
    </div>
  )
}

function PasswordModal({ onClose }: { onClose: () => void }) {
  const [current, setCurrent] = useState('')
  const [next, setNext] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)

  async function handleSubmit() {
    setError(null)
    try {
      await changePassword(current, next)
      setSuccess(true)
      setTimeout(onClose, 1200)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to change password')
    }
  }

  const inputClass =
    'w-full px-3 py-2 rounded-lg border border-ink/15 dark:border-paper/15 bg-paper dark:bg-ink text-ink dark:text-paper font-sans text-sm focus:outline-none focus:border-accent'

  return (
    <Modal title="Change password" onClose={onClose}>
      {success ? (
        <p className="font-sans text-sm text-signal-verified">Password updated.</p>
      ) : (
        <div className="flex flex-col gap-3">
          <input
            type="password"
            placeholder="Current password"
            className={inputClass}
            value={current}
            onChange={(e) => setCurrent(e.target.value)}
          />
          <input
            type="password"
            placeholder="New password"
            className={inputClass}
            value={next}
            onChange={(e) => setNext(e.target.value)}
          />
          {error && <p className="font-sans text-xs text-signal-contradicted">{error}</p>}
          <button
            onClick={handleSubmit}
            className="mt-1 py-2 rounded-lg bg-accent text-white font-sans text-sm font-medium hover:opacity-90"
          >
            Update password
          </button>
        </div>
      )}
    </Modal>
  )
}

function EmailModal({ onClose, onSuccess }: { onClose: () => void; onSuccess: (u: any) => void }) {
  const [password, setPassword] = useState('')
  const [newEmail, setNewEmail] = useState('')
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit() {
    setError(null)
    try {
      const updated = await changeEmail(password, newEmail)
      onSuccess(updated)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to change email')
    }
  }

  const inputClass =
    'w-full px-3 py-2 rounded-lg border border-ink/15 dark:border-paper/15 bg-paper dark:bg-ink text-ink dark:text-paper font-sans text-sm focus:outline-none focus:border-accent'

  return (
    <Modal title="Change email" onClose={onClose}>
      <div className="flex flex-col gap-3">
        <input
          type="password"
          placeholder="Current password"
          className={inputClass}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <input
          type="email"
          placeholder="New email"
          className={inputClass}
          value={newEmail}
          onChange={(e) => setNewEmail(e.target.value)}
        />
        {error && <p className="font-sans text-xs text-signal-contradicted">{error}</p>}
        <button
          onClick={handleSubmit}
          className="mt-1 py-2 rounded-lg bg-accent text-white font-sans text-sm font-medium hover:opacity-90"
        >
          Update email
        </button>
      </div>
    </Modal>
  )
}

function DeleteModal({ onClose, onDeleted }: { onClose: () => void; onDeleted: () => void }) {
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit() {
    setError(null)
    try {
      await deleteAccount(password)
      onDeleted()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete account')
    }
  }

  const inputClass =
    'w-full px-3 py-2 rounded-lg border border-ink/15 dark:border-paper/15 bg-paper dark:bg-ink text-ink dark:text-paper font-sans text-sm focus:outline-none focus:border-accent'

  return (
    <Modal title="Delete account" onClose={onClose}>
      <p className="font-sans text-sm text-ink/70 dark:text-paper/70 mb-4">
        This permanently deletes your account and all evaluation history. This cannot be undone.
      </p>
      <div className="flex flex-col gap-3">
        <input
          type="password"
          placeholder="Confirm your password"
          className={inputClass}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        {error && <p className="font-sans text-xs text-signal-contradicted">{error}</p>}
        <button
          onClick={handleSubmit}
          className="mt-1 py-2 rounded-lg bg-signal-contradicted text-white font-sans text-sm font-medium hover:opacity-90"
        >
          Delete my account
        </button>
      </div>
    </Modal>
  )
}