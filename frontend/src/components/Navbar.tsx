import { useLocation, Link } from 'react-router-dom'

const steps = [
  { path: '/', label: 'Upload' },
  { path: '/analysis', label: 'Analysis' },
  { path: '/interview', label: 'Interview' },
  { path: '/results', label: 'Results' },
]

export default function Navbar() {
  const location = useLocation()

  const getStepStatus = (step: typeof steps[0], index: number) => {
    const currentIndex = steps.findIndex(s => location.pathname.startsWith(s.path) && s.path !== '/')
      || (location.pathname === '/' ? 0 : -1)
    const isUpload = location.pathname === '/'
    const adjustedCurrent = isUpload ? 0 : steps.findIndex(s => location.pathname.startsWith(s.path))

    if (index < adjustedCurrent) return 'done'
    if (index === adjustedCurrent) return 'active'
    return ''
  }

  const currentStepIndex = location.pathname === '/'
    ? 0
    : steps.findIndex(s => s.path !== '/' && location.pathname.startsWith(s.path))

  return (
    <nav className="navbar">
      <Link to="/" className="navbar-logo">
        <div className="logo-icon">🎯</div>
        <span>Interview<span className="gradient-text">IQ</span></span>
      </Link>

      <div className="navbar-steps">
        {steps.map((step, i) => (
          <div key={step.path} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <div
              className={`step-dot ${i < currentStepIndex ? 'done' : i === currentStepIndex ? 'active' : ''}`}
              title={step.label}
            />
            {i < steps.length - 1 && (
              <div style={{ width: 20, height: 1, background: 'var(--border)' }} />
            )}
          </div>
        ))}
        <span style={{ marginLeft: '0.5rem', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Step {currentStepIndex + 1}/4
        </span>
      </div>
    </nav>
  )
}
