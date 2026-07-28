import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { pollStatus, AnalysisStatus } from '../api/client'

const agentSteps = [
  { label: 'Resume Agent', icon: '📄', desc: 'Extracting candidate profile' },
  { label: 'Job Agent', icon: '💼', desc: 'Parsing job requirements' },
  { label: 'Skill Gap Agent', icon: '📊', desc: 'Comparing skills vs requirements' },
  { label: 'Planning Agent', icon: '🎯', desc: 'Designing interview strategy' },
  { label: 'Question Agent', icon: '❓', desc: 'Generating personalized questions' },
]

function ScoreRing({ score, label }: { score: number; label: string }) {
  const r = 48
  const c = 2 * Math.PI * r
  const fill = c - (c * score) / 100
  const color = score >= 70 ? '#22c55e' : score >= 50 ? '#eab308' : '#ef4444'

  return (
    <div className="score-ring-container">
      <div className="score-ring">
        <svg viewBox="0 0 120 120" width="120" height="120">
          <circle cx="60" cy="60" r={r} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth="8" />
          <circle
            cx="60" cy="60" r={r} fill="none"
            stroke={color} strokeWidth="8"
            strokeDasharray={c} strokeDashoffset={fill}
            strokeLinecap="round"
            style={{ transition: 'stroke-dashoffset 1s ease' }}
          />
        </svg>
        <div className="score-text" style={{ color }}>
          {score}%
          <span className="score-label">match</span>
        </div>
      </div>
      <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>{label}</div>
    </div>
  )
}

export default function AnalysisPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const navigate = useNavigate()

  const [status, setStatus] = useState<AnalysisStatus | null>(null)
  const [error, setError] = useState('')
  const [currentAgentStep, setCurrentAgentStep] = useState(0)
  const [ready, setReady] = useState(false)

  // Animate agent steps while loading — 30 s per step matches typical LLM latency
  useEffect(() => {
    if (ready) return
    const interval = setInterval(() => {
      setCurrentAgentStep(s => Math.min(s + 1, agentSteps.length - 1))
    }, 30000)
    return () => clearInterval(interval)
  }, [ready])

  // Poll for status — stops automatically on 'ready' or any 'error' status
  useEffect(() => {
    if (!sessionId) return

    // Use a ref so the interval ID is accessible inside the async poll callback
    let intervalId: ReturnType<typeof setInterval> | null = null

    const poll = async () => {
      try {
        const data = await pollStatus(sessionId)
        setStatus(data)

        if (data.status === 'ready') {
          setReady(true)
          setCurrentAgentStep(agentSteps.length)
          // Stop polling — analysis is complete
          if (intervalId !== null) clearInterval(intervalId)
        } else if (data.status.startsWith('error')) {
          // Stop polling — pipeline errored out, no point continuing
          if (intervalId !== null) clearInterval(intervalId)
          // Strip the "error: " prefix for a cleaner user-facing message
          const msg = data.status.replace(/^error:\s*/i, '')
          setError(msg || 'Analysis pipeline failed. Please try again.')
        }
      } catch (e: any) {
        // Network / server error — stop polling to avoid hammering the server
        if (intervalId !== null) clearInterval(intervalId)
        setError(e?.response?.data?.detail || 'Failed to get status. Please refresh the page.')
      }
    }

    poll()
    intervalId = setInterval(poll, 5000)
    return () => { if (intervalId !== null) clearInterval(intervalId) }
  }, [sessionId])

  const skillGap = status?.skill_gap
  const candidateProfile = status?.candidate_profile
  const jobProfile = status?.job_profile
  const interviewPlan = status?.interview_plan

  return (
    <main className="page">
      <div className="animate-fade-in">
        <h2>📊 Analysis Report</h2>
        <p style={{ marginTop: '0.5rem' }}>
          {ready
            ? `${candidateProfile?.name || 'Candidate'} · ${jobProfile?.role || 'Target Role'}`
            : 'Multi-Agent pipeline is running...'}
        </p>
      </div>

      {/* Loading state */}
      {!ready && !error && (
        <div className="card" style={{ marginTop: '2rem', padding: '2rem' }}>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {agentSteps.map((step, i) => (
              <div key={step.label} style={{
                display: 'flex', alignItems: 'center', gap: '1rem',
                opacity: i <= currentAgentStep ? 1 : 0.35,
                transition: 'opacity 0.5s ease',
              }}>
                <div style={{
                  width: 40, height: 40, borderRadius: '50%', fontSize: '1.1rem',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  background: i < currentAgentStep
                    ? 'rgba(34,197,94,0.2)'
                    : i === currentAgentStep
                    ? 'rgba(124,58,237,0.2)'
                    : 'rgba(255,255,255,0.05)',
                  border: `2px solid ${i < currentAgentStep ? 'rgba(34,197,94,0.5)' : i === currentAgentStep ? 'rgba(124,58,237,0.5)' : 'rgba(255,255,255,0.1)'}`,
                  transition: 'all 0.5s ease',
                }}>
                  {i < currentAgentStep ? '✓' : step.icon}
                </div>
                <div>
                  <div style={{ fontWeight: 600, fontSize: '0.95rem' }}>{step.label}</div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{step.desc}</div>
                </div>
                {i === currentAgentStep && (
                  <div className="loading-dots" style={{ marginLeft: 'auto' }}>
                    <span /><span /><span />
                  </div>
                )}
                {i < currentAgentStep && (
                  <span style={{ marginLeft: 'auto', color: 'var(--green)', fontWeight: 600 }}>Done</span>
                )}
              </div>
            ))}
          </div>
          <div style={{ marginTop: '1.5rem', color: 'var(--text-muted)', fontSize: '0.85rem', textAlign: 'center' }}>
            This may take 1-3 minutes depending on your hardware.
          </div>
        </div>
      )}

      {/* Error */}
      {error && (
        <div style={{ marginTop: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div className="alert alert-error">
            <span>⚠️</span>
            <span>{error}</span>
          </div>
          <button
            className="btn btn-secondary"
            onClick={() => navigate('/')}
            style={{ alignSelf: 'flex-start' }}
          >
            ← Try Again with a new upload
          </button>
        </div>
      )}

      {/* Results */}
      {ready && skillGap && (
        <div style={{ marginTop: '2rem', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>

          {/* Match Score + Profiles */}
          <div className="grid-2">
            <div className="card-accent" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem', padding: '2rem' }}>
              <ScoreRing score={skillGap.match_score || 0} label="Candidate-Job Match" />
              <div style={{ textAlign: 'center' }}>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  {skillGap.summary || ''}
                </div>
              </div>
            </div>

            <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Candidate</div>
                <div style={{ fontWeight: 700, fontSize: '1.1rem', marginTop: '0.25rem' }}>{candidateProfile?.name}</div>
                <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>{candidateProfile?.seniority_level?.toUpperCase()} · {candidateProfile?.years_of_experience} yrs exp</div>
              </div>
              <div className="divider" />
              <div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Target Role</div>
                <div style={{ fontWeight: 700, fontSize: '1.1rem', marginTop: '0.25rem' }}>{jobProfile?.role}</div>
                <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>{jobProfile?.company || 'Company'} · {jobProfile?.experience_required}</div>
              </div>
            </div>
          </div>

          {/* Skill Gap */}
          <div className="card section">
            <div className="section-header">
              <div className="section-title"><span>🔍</span> Skill Analysis</div>
            </div>

            {skillGap.matched_skills?.length > 0 && (
              <div style={{ marginBottom: '1rem' }}>
                <div style={{ fontSize: '0.8rem', color: 'var(--green)', fontWeight: 600, marginBottom: '0.6rem' }}>
                  ✓ MATCHED ({skillGap.matched_skills.length})
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                  {skillGap.matched_skills.map((s: string) => (
                    <span key={s} className="skill-tag matched">✓ {s}</span>
                  ))}
                </div>
              </div>
            )}

            {skillGap.missing_skills?.length > 0 && (
              <div style={{ marginBottom: '1rem' }}>
                <div style={{ fontSize: '0.8rem', color: 'var(--red)', fontWeight: 600, marginBottom: '0.6rem' }}>
                  ✗ MISSING ({skillGap.missing_skills.length})
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                  {skillGap.missing_skills.map((s: string) => (
                    <span key={s} className="skill-tag missing">✗ {s}</span>
                  ))}
                </div>
              </div>
            )}

            {skillGap.bonus_skills?.length > 0 && (
              <div>
                <div style={{ fontSize: '0.8rem', color: 'var(--blue)', fontWeight: 600, marginBottom: '0.6rem' }}>
                  ★ BONUS ({skillGap.bonus_skills.length})
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                  {skillGap.bonus_skills.map((s: string) => (
                    <span key={s} className="skill-tag bonus">★ {s}</span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Interview Plan */}
          {interviewPlan && (
            <div className="card section">
              <div className="section-title" style={{ marginBottom: '1.25rem' }}>🎯 Interview Strategy</div>
              <div className="grid-3" style={{ marginBottom: '1.25rem' }}>
                <div style={{ textAlign: 'center' }}>
                  <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--accent-1)' }}>
                    {interviewPlan.question_distribution?.technical || 60}%
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Technical</div>
                </div>
                <div style={{ textAlign: 'center' }}>
                  <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--blue)' }}>
                    {interviewPlan.question_distribution?.behavioral || 20}%
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Behavioral</div>
                </div>
                <div style={{ textAlign: 'center' }}>
                  <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--green)' }}>
                    {interviewPlan.question_distribution?.project_based || 20}%
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Project-Based</div>
                </div>
              </div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                {(interviewPlan.focus_areas || []).map((area: string) => (
                  <span key={area} className="skill-tag neutral">{area}</span>
                ))}
              </div>
              {interviewPlan.interview_rationale && (
                <div style={{ marginTop: '1rem', padding: '0.75rem 1rem', background: 'rgba(124,58,237,0.08)', borderRadius: 'var(--radius-sm)', fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                  💡 {interviewPlan.interview_rationale}
                </div>
              )}
            </div>
          )}

          {/* CTA */}
          <button
            id="btn-start-interview"
            className="btn btn-primary btn-lg"
            onClick={() => navigate(`/interview/${sessionId}`)}
            style={{ width: '100%', justifyContent: 'center' }}
          >
            <span>🎙️</span>
            <span>Start Interview — {interviewPlan?.total_questions || 8} Questions</span>
          </button>
        </div>
      )}
    </main>
  )
}
