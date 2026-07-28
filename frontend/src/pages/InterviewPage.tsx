import { useEffect, useRef, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { startInterview, submitAnswer, AnswerResponse } from '../api/client'

interface Message {
  role: 'ai' | 'user'
  text: string
  category?: string
  questionNumber?: number
}

export default function InterviewPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const navigate = useNavigate()

  const [messages, setMessages] = useState<Message[]>([])
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)
  const [started, setStarted] = useState(false)
  const [currentQ, setCurrentQ] = useState(1)
  const [totalQ, setTotalQ] = useState(8)
  const [complete, setComplete] = useState(false)
  const [error, setError] = useState('')
  const [currentCategory, setCurrentCategory] = useState('')

  const messagesEndRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => { scrollToBottom() }, [messages])

  useEffect(() => {
    if (!sessionId) return
    initInterview()
  }, [sessionId])

  const initInterview = async () => {
    try {
      setLoading(true)
      const data = await startInterview(sessionId!)
      setTotalQ(data.total_questions)
      setCurrentQ(data.question_number)
      setCurrentCategory(data.category)
      setStarted(true)

      setMessages([
        {
          role: 'ai',
          text: `Welcome! I'll be conducting your technical interview today. We have ${data.total_questions} questions prepared based on your resume and the target role.\n\nLet's begin!`,
        },
        {
          role: 'ai',
          text: data.question,
          category: data.category,
          questionNumber: data.question_number,
        },
      ])
    } catch (e: any) {
      setError(e?.response?.data?.detail || 'Failed to start interview.')
    } finally {
      setLoading(false)
    }
  }

  const handleSendAnswer = async () => {
    if (!answer.trim() || loading || complete) return

    const userText = answer.trim()
    setAnswer('')
    setLoading(true)
    setError('')

    // Add user message
    setMessages(prev => [...prev, { role: 'user', text: userText }])

    try {
      const response: AnswerResponse = await submitAnswer(sessionId!, userText)

      if (response.is_complete || response.type === 'complete') {
        setMessages(prev => [
          ...prev,
          {
            role: 'ai',
            text: response.message || 'Thank you for completing the interview! Your results are being prepared.',
          },
        ])
        setComplete(true)
        setTimeout(() => navigate(`/results/${sessionId}`), 3000)
        return
      }

      if (response.question) {
        setCurrentQ(response.question_number || currentQ)
        setCurrentCategory(response.category || '')

        setMessages(prev => [
          ...prev,
          {
            role: 'ai',
            text: response.question!,
            category: response.category,
            questionNumber: response.question_number,
          },
        ])
      }
    } catch (e: any) {
      setError(e?.response?.data?.detail || 'Failed to submit answer.')
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSendAnswer()
    }
  }

  const categoryColor: Record<string, string> = {
    technical: 'var(--accent-1)',
    behavioral: 'var(--blue)',
    project_based: 'var(--green)',
  }

  const progressPct = Math.round(((currentQ - 1) / totalQ) * 100)

  return (
    <main className="page" style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 64px)', paddingBottom: '1rem' }}>

      {/* Header */}
      <div style={{ marginBottom: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.75rem' }}>
          <div>
            <h3>🎙️ Live Interview</h3>
            <p style={{ fontSize: '0.85rem', margin: 0 }}>
              Question {currentQ} of {totalQ}
              {currentCategory && (
                <span style={{ marginLeft: '0.5rem', color: categoryColor[currentCategory] || 'var(--text-muted)', fontWeight: 600, textTransform: 'capitalize' }}>
                  · {currentCategory.replace('_', ' ')}
                </span>
              )}
            </p>
          </div>
          {complete && (
            <span className="badge badge-green">✓ Completed</span>
          )}
        </div>
        <div className="progress-bar">
          <div className="progress-fill" style={{ width: `${progressPct}%` }} />
        </div>
      </div>

      {/* Messages */}
      <div style={{
        flex: 1,
        overflowY: 'auto',
        display: 'flex',
        flexDirection: 'column',
        gap: '1.25rem',
        padding: '0.5rem 0',
        marginBottom: '1rem',
      }}>
        {messages.map((msg, i) => (
          <div key={i} className={`chat-bubble ${msg.role}`}>
            <div className={`chat-avatar ${msg.role}`}>
              {msg.role === 'ai' ? '🤖' : '👤'}
            </div>
            <div className={`chat-text ${msg.role}`}>
              {msg.questionNumber && (
                <div style={{
                  fontSize: '0.7rem', fontWeight: 700, textTransform: 'uppercase',
                  letterSpacing: '0.08em', marginBottom: '0.5rem',
                  color: categoryColor[msg.category || ''] || 'var(--accent-1)',
                }}>
                  Q{msg.questionNumber} · {msg.category?.replace('_', ' ')}
                </div>
              )}
              <div style={{ whiteSpace: 'pre-wrap' }}>{msg.text}</div>
            </div>
          </div>
        ))}

        {loading && (
          <div className="chat-bubble ai">
            <div className="chat-avatar ai">🤖</div>
            <div className="chat-text ai">
              <div className="loading-dots"><span /><span /><span /></div>
            </div>
          </div>
        )}

        {complete && !loading && (
          <div className="chat-bubble ai">
            <div className="chat-avatar ai">🎉</div>
            <div className="chat-text ai">
              <div style={{ fontWeight: 600, marginBottom: '0.25rem' }}>Interview Complete!</div>
              <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                Redirecting to your results page in a moment...
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Error */}
      {error && (
        <div className="alert alert-error" style={{ marginBottom: '0.75rem' }}>
          <span>⚠️</span><span>{error}</span>
        </div>
      )}

      {/* Input */}
      {!complete && started && (
        <div style={{
          background: 'var(--bg-card)',
          border: '1px solid var(--border)',
          borderRadius: 'var(--radius-lg)',
          padding: '1rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '0.75rem',
        }}>
          <textarea
            ref={textareaRef}
            id="answer-input"
            className="input-field"
            placeholder="Type your answer here... (Enter to send, Shift+Enter for new line)"
            value={answer}
            onChange={e => setAnswer(e.target.value)}
            onKeyDown={handleKeyDown}
            rows={3}
            style={{ resize: 'none', border: 'none', background: 'transparent', padding: '0' }}
            disabled={loading}
          />
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              Press <kbd style={{ padding: '0.15rem 0.4rem', background: 'rgba(255,255,255,0.1)', borderRadius: '4px', fontSize: '0.7rem' }}>Enter</kbd> to send
            </span>
            <button
              id="btn-send-answer"
              className="btn btn-primary btn-sm"
              onClick={handleSendAnswer}
              disabled={!answer.trim() || loading}
            >
              {loading ? <div className="spinner" style={{ width: 16, height: 16 }} /> : <>Send →</>}
            </button>
          </div>
        </div>
      )}

      {complete && (
        <button
          className="btn btn-primary"
          onClick={() => navigate(`/results/${sessionId}`)}
          style={{ width: '100%', justifyContent: 'center' }}
        >
          <span>📊</span> View Results & Roadmap
        </button>
      )}
    </main>
  )
}
