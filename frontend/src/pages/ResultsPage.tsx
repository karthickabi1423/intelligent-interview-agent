import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getFullSession } from '../api/client'

function ScoreCard({ label, score, icon }: { label: string; score: number; icon: string }) {
  const color = score >= 70 ? 'var(--green)' : score >= 50 ? 'var(--yellow)' : 'var(--red)'
  const bgColor = score >= 70 ? 'rgba(34,197,94,0.1)' : score >= 50 ? 'rgba(234,179,8,0.1)' : 'rgba(239,68,68,0.1)'

  return (
    <div className="card" style={{ textAlign: 'center', background: bgColor, border: `1px solid ${color}30` }}>
      <div style={{ fontSize: '1.75rem', marginBottom: '0.5rem' }}>{icon}</div>
      <div style={{ fontSize: '2rem', fontWeight: 800, color }}>{score}</div>
      <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>{label}</div>
    </div>
  )
}

function RoadmapItem({ item, index }: { item: any; index: number }) {
  const priorityEmoji: Record<string, string> = { high: '🔴', medium: '🟡', low: '🟢' }
  const [expanded, setExpanded] = useState(false)

  return (
    <div className="roadmap-item animate-slide-in" style={{ animationDelay: `${index * 0.1}s` }}>
      <div className={`roadmap-dot ${item.priority}`}>
        {priorityEmoji[item.priority] || '⚪'}
      </div>
      <div className="card" style={{ flex: 1 }}>
        <div
          style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', cursor: 'pointer' }}
          onClick={() => setExpanded(!expanded)}
        >
          <div>
            <div style={{ fontWeight: 600 }}>{item.skill}</div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
              ~{item.estimated_weeks} week{item.estimated_weeks !== 1 ? 's' : ''} · {item.priority} priority
            </div>
          </div>
          <span style={{ color: 'var(--text-muted)', transition: 'transform 0.2s', transform: expanded ? 'rotate(180deg)' : 'none' }}>
            ▼
          </span>
        </div>

        {expanded && (
          <div style={{ marginTop: '0.75rem', borderTop: '1px solid var(--border)', paddingTop: '0.75rem' }}>
            {item.reason && (
              <p style={{ fontSize: '0.875rem', marginBottom: '0.75rem' }}>{item.reason}</p>
            )}
            {item.resources?.length > 0 && (
              <div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, marginBottom: '0.5rem', textTransform: 'uppercase' }}>
                  Resources
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                  {item.resources.map((r: any, i: number) => (
                    <div key={i} style={{
                      display: 'flex', gap: '0.5rem', fontSize: '0.875rem',
                      padding: '0.5rem 0.75rem', background: 'rgba(255,255,255,0.04)',
                      borderRadius: 'var(--radius-sm)',
                    }}>
                      <span style={{ color: 'var(--accent-1)' }}>📚</span>
                      <div>
                        <div style={{ fontWeight: 500 }}>{r.title}</div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{r.type} · {r.url_or_description}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default function ResultsPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const navigate = useNavigate()

  const [session, setSession] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!sessionId) return
    fetchResults()
  }, [sessionId])

  const fetchResults = async () => {
    try {
      const data = await getFullSession(sessionId!)
      setSession(data)
    } catch (e: any) {
      setError(e?.response?.data?.detail || 'Failed to load results.')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <main className="page" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '50vh' }}>
        <div style={{ textAlign: 'center' }}>
          <div className="loading-dots" style={{ justifyContent: 'center', marginBottom: '1rem' }}>
            <span /><span /><span />
          </div>
          <p>Loading your results...</p>
        </div>
      </main>
    )
  }

  if (error) {
    return (
      <main className="page">
        <div className="alert alert-error"><span>⚠️</span><span>{error}</span></div>
      </main>
    )
  }

  const scorecard = session?.scorecard || {}
  const roadmap = session?.roadmap || {}
  const candidate = session?.candidate_profile || {}
  const job = session?.job_profile || {}

  return (
    <main className="page animate-fade-in">
      {/* Header */}
      <div style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
          <h2>🏆 Interview Results</h2>
          <span className="badge badge-green">Completed</span>
        </div>
        <p style={{ marginTop: '0.5rem' }}>
          {candidate.name} · {job.role || 'Target Role'}
        </p>
      </div>

      {/* Score Summary */}
      <div className="section">
        <div className="section-title" style={{ marginBottom: '1.25rem' }}>📊 Overall Performance</div>
        <div className="grid-3">
          <ScoreCard label="Technical Accuracy" score={scorecard.technical_score || 0} icon="⚙️" />
          <ScoreCard label="Completeness" score={scorecard.completeness_score || 0} icon="📋" />
          <ScoreCard label="Communication" score={scorecard.communication_score || 0} icon="🗣️" />
        </div>

        {scorecard.overall_score !== undefined && (
          <div className="card-accent" style={{ marginTop: '1.25rem', textAlign: 'center', padding: '1.5rem' }}>
            <div style={{ fontSize: '3.5rem', fontWeight: 800, background: 'var(--accent-grad)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              {scorecard.overall_score}
            </div>
            <div style={{ fontSize: '1rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>Overall Score / 100</div>
            {scorecard.summary && (
              <p style={{ marginTop: '1rem', fontSize: '0.9rem', maxWidth: 500, marginLeft: 'auto', marginRight: 'auto' }}>
                {scorecard.summary}
              </p>
            )}
          </div>
        )}
      </div>

      {/* Per-Question Breakdown */}
      {scorecard.per_question?.length > 0 && (
        <div className="section">
          <div className="section-title" style={{ marginBottom: '1.25rem' }}>🔎 Question-by-Question Breakdown</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {scorecard.per_question.map((q: any, i: number) => {
              const avg = Math.round(((q.technical_score || 0) + (q.completeness_score || 0) + (q.communication_score || 0)) / 3)
              const color = avg >= 7 ? 'var(--green)' : avg >= 5 ? 'var(--yellow)' : 'var(--red)'
              return (
                <div key={i} className="card" style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                  <div style={{
                    minWidth: 48, height: 48, borderRadius: '50%',
                    background: `${color}20`, border: `2px solid ${color}50`,
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    fontWeight: 700, fontSize: '1rem', color,
                  }}>
                    {avg}
                  </div>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ fontWeight: 600, fontSize: '0.9rem', marginBottom: '0.25rem' }}>
                      Q{q.question_number}: {q.question}
                    </div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                      Technical: {q.technical_score}/10 · Completeness: {q.completeness_score}/10 · Communication: {q.communication_score}/10
                    </div>
                    {q.feedback && (
                      <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', background: 'rgba(255,255,255,0.03)', padding: '0.5rem 0.75rem', borderRadius: 'var(--radius-sm)', borderLeft: `3px solid ${color}` }}>
                        {q.feedback}
                      </div>
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Learning Roadmap */}
      {roadmap.learning_plan?.length > 0 && (
        <div className="section">
          <div className="section-title" style={{ marginBottom: '0.75rem' }}>🗺️ Personalized Learning Roadmap</div>
          <p style={{ marginBottom: '1.5rem', fontSize: '0.875rem' }}>
            Prioritized skill development plan based on your interview performance and skill gaps.
          </p>

          {roadmap.weak_areas?.length > 0 && (
            <div style={{ marginBottom: '1.5rem', display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
              {roadmap.weak_areas.map((area: string) => (
                <span key={area} className="skill-tag missing">⚡ {area}</span>
              ))}
            </div>
          )}

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            {roadmap.learning_plan.map((item: any, i: number) => (
              <RoadmapItem key={i} item={item} index={i} />
            ))}
          </div>
        </div>
      )}

      {/* Next Steps */}
      {roadmap.next_steps?.length > 0 && (
        <div className="section">
          <div className="card-accent">
            <div className="section-title" style={{ marginBottom: '1rem' }}>🚀 Immediate Next Steps</div>
            <ol style={{ paddingLeft: '1.25rem', display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
              {roadmap.next_steps.map((step: string, i: number) => (
                <li key={i} style={{ fontSize: '0.95rem', color: 'var(--text-secondary)' }}>{step}</li>
              ))}
            </ol>
          </div>
        </div>
      )}

      {/* Restart */}
      <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
        <button className="btn btn-secondary" onClick={() => navigate('/')}>
          ← Start New Session
        </button>
        <button
          className="btn btn-primary"
          onClick={() => navigate(`/interview/${sessionId}`)}
          style={{ opacity: 0.7 }}
          disabled
        >
          🔄 Retry Interview (Coming Soon)
        </button>
      </div>
    </main>
  )
}
