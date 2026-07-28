import { useState, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { uploadResume, analyzeJD } from '../api/client'

type JDMode = 'url' | 'paste'

export default function UploadPage() {
  const navigate = useNavigate()

  const [file, setFile] = useState<File | null>(null)
  const [dragOver, setDragOver] = useState(false)
  const [jdMode, setJdMode] = useState<JDMode>('url')
  const [jdUrl, setJdUrl] = useState('')
  const [jdText, setJdText] = useState('')
  const [loading, setLoading] = useState(false)
  const [loadingStep, setLoadingStep] = useState('')
  const [error, setError] = useState('')
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleFileDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const dropped = e.dataTransfer.files[0]
    if (dropped) setFile(dropped)
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files?.[0]) setFile(e.target.files[0])
  }

  const isValidUrl = (s: string) => s.startsWith('http://') || s.startsWith('https://')
  const canSubmit = file && (
    jdMode === 'url' ? (jdUrl.trim() && isValidUrl(jdUrl.trim())) : jdText.trim()
  )

  const handleSubmit = async () => {
    if (!canSubmit) return
    setLoading(true)
    setError('')

    try {
      // Step 1: Upload resume
      setLoadingStep('📄 Parsing your resume...')
      const { session_id } = await uploadResume(file!)

      // Step 2: Submit JD and trigger pipeline
      setLoadingStep('🔍 Analyzing job description...')
      await analyzeJD(
        session_id,
        jdMode === 'url' ? jdUrl : undefined,
        jdMode === 'paste' ? jdText : undefined,
      )

      setLoadingStep('🤖 Agents are working (this takes 1-2 minutes)...')

      // Navigate to analysis page — it will poll for completion
      navigate(`/analysis/${session_id}`)
    } catch (err: any) {
      setError(err?.response?.data?.detail || err.message || 'Something went wrong.')
      setLoading(false)
    }
  }

  return (
    <main className="page" style={{ paddingTop: '3rem' }}>
      {/* Hero */}
      <div style={{ textAlign: 'center', marginBottom: '3.5rem' }} className="animate-fade-in">
        <div style={{
          display: 'inline-flex', alignItems: 'center', gap: '0.5rem',
          padding: '0.4rem 1rem', borderRadius: '999px',
          background: 'rgba(124,58,237,0.12)', border: '1px solid rgba(124,58,237,0.3)',
          fontSize: '0.8rem', color: 'var(--accent-1)', marginBottom: '1.5rem',
          fontWeight: 600,
        }}>
          ✦ Multi-Agent AI Platform
        </div>
        <h1>
          Interview Prep,{' '}
          <span className="gradient-text">Personalized by AI</span>
        </h1>
        <p style={{ maxWidth: 560, margin: '1.25rem auto 0', fontSize: '1.05rem' }}>
          Upload your resume and target job description. Our 8-agent AI system
          analyzes skill gaps, generates tailored questions, conducts the interview,
          and creates your learning roadmap.
        </p>

        {/* Agent badges */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', justifyContent: 'center', marginTop: '1.75rem' }}>
          {['Resume Agent', 'JD Agent', 'Skill Gap Agent', 'Planning Agent', 'Question Agent', 'Interview Agent', 'Evaluation Agent', 'Roadmap Agent'].map(name => (
            <span key={name} className="skill-tag neutral">{name}</span>
          ))}
        </div>
      </div>

      {/* Form */}
      <div style={{ maxWidth: 680, margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>

        {/* Resume Upload */}
        <div className="card animate-slide-in">
          <div className="section-title" style={{ marginBottom: '1rem' }}>
            <span>📄</span> Upload Resume
          </div>

          <div
            className={`drop-zone ${file ? 'file-selected' : ''} ${dragOver ? 'drag-over' : ''}`}
            onDragOver={e => { e.preventDefault(); setDragOver(true) }}
            onDragLeave={() => setDragOver(false)}
            onDrop={handleFileDrop}
            onClick={() => fileInputRef.current?.click()}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,.doc"
              onChange={handleFileChange}
              style={{ display: 'none' }}
            />
            {file ? (
              <>
                <div className="drop-zone-icon">✅</div>
                <div className="file-name">{file.name}</div>
                <div className="drop-zone-hint" style={{ marginTop: '0.5rem' }}>Click to change file</div>
              </>
            ) : (
              <>
                <div className="drop-zone-icon">📎</div>
                <div className="drop-zone-text">Drag & drop your resume here, or click to browse</div>
                <div className="drop-zone-hint">Supports PDF and DOCX • Max 10 MB</div>
              </>
            )}
          </div>
        </div>

        {/* JD Input */}
        <div className="card animate-slide-in" style={{ animationDelay: '0.1s' }}>
          <div className="section-title" style={{ marginBottom: '1rem' }}>
            <span>💼</span> Job Description
          </div>

          <div className="tabs" style={{ marginBottom: '1.25rem' }}>
            <button
              id="tab-url"
              className={`tab-btn ${jdMode === 'url' ? 'active' : ''}`}
              onClick={() => setJdMode('url')}
            >
              🔗 URL (Auto-Scrape)
            </button>
            <button
              id="tab-paste"
              className={`tab-btn ${jdMode === 'paste' ? 'active' : ''}`}
              onClick={() => setJdMode('paste')}
            >
              📋 Paste Text
            </button>
          </div>

          {jdMode === 'url' ? (
            <div className="input-group">
              <label className="input-label" htmlFor="jd-url">Job Posting URL</label>
              <input
                id="jd-url"
                className="input-field"
                type="url"
                placeholder="https://linkedin.com/jobs/view/..."
                value={jdUrl}
                onChange={e => setJdUrl(e.target.value)}
              />
              {jdUrl.trim() && !isValidUrl(jdUrl.trim()) ? (
                <div style={{ fontSize: '0.8rem', color: 'var(--red)', marginTop: '0.4rem' }}>
                  ⚠️ That doesn't look like a URL. Switch to <strong>📋 Paste Text</strong> to paste the job description directly.
                </div>
              ) : (
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  We'll scrape the job description automatically
                </div>
              )}
            </div>
          ) : (
            <div className="input-group">
              <label className="input-label" htmlFor="jd-text">Paste Job Description</label>
              <textarea
                id="jd-text"
                className="input-field"
                placeholder="Paste the full job description here..."
                value={jdText}
                onChange={e => setJdText(e.target.value)}
                style={{ minHeight: 180 }}
              />
            </div>
          )}
        </div>

        {/* Error */}
        {error && (
          <div className="alert alert-error">
            <span>⚠️</span>
            <span>{error}</span>
          </div>
        )}

        {/* Submit */}
        <button
          id="btn-start-analysis"
          className="btn btn-primary btn-lg"
          onClick={handleSubmit}
          disabled={!canSubmit || loading}
          style={{ width: '100%', justifyContent: 'center' }}
        >
          {loading ? (
            <>
              <div className="spinner" />
              <span>{loadingStep}</span>
            </>
          ) : (
            <>
              <span>🚀</span>
              <span>Start AI Analysis</span>
            </>
          )}
        </button>

        {/* Tech Stack Note */}
        <div style={{ textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.8rem' }}>
          Powered by CrewAI · Ollama (qwen2.5:7b) · ChromaDB RAG · FastAPI
        </div>
      </div>
    </main>
  )
}
