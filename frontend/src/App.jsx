import { useState, useEffect } from 'react'
import axios from 'axios'
import { Activity, Brain, Code2, Database, Cpu, Search, ChevronRight, CheckCircle, XCircle, Clock, Zap } from 'lucide-react'

const API = 'http://localhost:8000'

const css = `
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
  :root {
    --bg: #0a0a0f; --surface: #111118; --surface2: #16161f;
    --border: #1e1e2e; --text: #e2e8f0; --muted: #64748b;
    --primary: #6366f1; --primary-glow: #6366f133;
    --green: #22c55e; --red: #ef4444; --yellow: #eab308;
    --cyan: #06b6d4;
  }
  body { background: var(--bg); color: var(--text); font-family: 'Inter', sans-serif; min-height: 100vh; }
  .app { display: grid; grid-template-rows: 56px 1fr; min-height: 100vh; }
  .nav { background: var(--surface); border-bottom: 1px solid var(--border); display: flex; align-items: center; padding: 0 24px; gap: 12px; position: sticky; top: 0; z-index: 50; }
  .nav-logo { display: flex; align-items: center; gap: 8px; font-weight: 700; font-size: 16px; }
  .nav-logo svg { color: var(--primary); }
  .nav-badge { background: var(--primary-glow); color: var(--primary); font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 99px; border: 1px solid var(--primary); margin-left: 4px; }
  .main { display: grid; grid-template-columns: 260px 1fr; gap: 0; }
  .sidebar { background: var(--surface); border-right: 1px solid var(--border); padding: 20px 12px; display: flex; flex-direction: column; gap: 4px; }
  .nav-item { display: flex; align-items: center; gap: 10px; padding: 8px 12px; border-radius: 8px; cursor: pointer; font-size: 14px; color: var(--muted); transition: all 0.15s; border: none; background: none; width: 100%; text-align: left; }
  .nav-item:hover { background: var(--surface2); color: var(--text); }
  .nav-item.active { background: var(--primary-glow); color: var(--primary); }
  .content { padding: 24px; overflow-y: auto; }
  .page-title { font-size: 22px; font-weight: 700; margin-bottom: 6px; }
  .page-sub { color: var(--muted); font-size: 14px; margin-bottom: 24px; }
  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }
  .grid4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 20px; }
  .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
  .card-title { font-size: 12px; color: var(--muted); font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 8px; }
  .card-value { font-size: 28px; font-weight: 700; font-family: 'JetBrains Mono', monospace; }
  .card-value.green { color: var(--green); }
  .card-value.primary { color: var(--primary); }
  .card-value.yellow { color: var(--yellow); }
  .card-value.cyan { color: var(--cyan); }
  .btn { display: inline-flex; align-items: center; gap: 8px; padding: 10px 20px; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; border: none; transition: all 0.15s; }
  .btn-primary { background: var(--primary); color: white; }
  .btn-primary:hover:not(:disabled) { background: #4f46e5; }
  .btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
  .btn-ghost { background: var(--surface2); color: var(--text); border: 1px solid var(--border); }
  .btn-ghost:hover { border-color: var(--primary); color: var(--primary); }
  .input { background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; padding: 10px 14px; color: var(--text); font-size: 14px; width: 100%; outline: none; font-family: inherit; }
  .input:focus { border-color: var(--primary); }
  .textarea { background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; padding: 12px 14px; color: var(--text); font-size: 14px; width: 100%; outline: none; font-family: 'JetBrains Mono', monospace; resize: vertical; min-height: 80px; }
  .textarea:focus { border-color: var(--primary); }
  .badge { display: inline-flex; align-items: center; gap: 4px; padding: 3px 10px; border-radius: 99px; font-size: 11px; font-weight: 600; }
  .badge-green { background: #22c55e22; color: var(--green); border: 1px solid #22c55e44; }
  .badge-red { background: #ef444422; color: var(--red); border: 1px solid #ef444444; }
  .badge-yellow { background: #eab30822; color: var(--yellow); border: 1px solid #eab30844; }
  .badge-primary { background: var(--primary-glow); color: var(--primary); border: 1px solid #6366f155; }
  .dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
  .dot-green { background: var(--green); box-shadow: 0 0 6px var(--green); }
  .dot-red { background: var(--red); }
  .dot-yellow { background: var(--yellow); animation: pulse 1.5s infinite; }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.4} }
  .log-box { background: #0d0d14; border: 1px solid var(--border); border-radius: 8px; padding: 16px; font-family: 'JetBrains Mono', monospace; font-size: 12px; max-height: 280px; overflow-y: auto; line-height: 1.8; }
  .log-line { color: #94a3b8; }
  .log-line.success { color: var(--green); }
  .log-line.error { color: var(--red); }
  .log-line.info { color: var(--cyan); }
  .log-line.step { color: var(--primary); font-weight: 600; }
  .service-row { display: flex; align-items: center; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid var(--border); }
  .service-row:last-child { border-bottom: none; }
  .result-row { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid var(--border); font-size: 14px; }
  .result-row:last-child { border-bottom: none; }
  .metric-key { color: var(--muted); font-family: 'JetBrains Mono', monospace; font-size: 12px; }
  .metric-val { font-family: 'JetBrains Mono', monospace; font-size: 13px; font-weight: 600; color: var(--primary); }
  .search-result { background: var(--surface2); border: 1px solid var(--border); border-radius: 8px; padding: 12px; margin-bottom: 8px; }
  .search-score { font-size: 11px; font-family: 'JetBrains Mono', monospace; color: var(--cyan); margin-bottom: 4px; }
  .search-text { font-size: 13px; line-height: 1.5; }
  .divider { height: 1px; background: var(--border); margin: 16px 0; }
  .section-label { font-size: 12px; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 12px; }
  .pipeline-steps { display: flex; gap: 0; margin-bottom: 24px; }
  .pipeline-step { flex: 1; display: flex; flex-direction: column; align-items: center; position: relative; }
  .pipeline-step:not(:last-child)::after { content:''; position:absolute; top:16px; left:50%; width:100%; height:2px; background:var(--border); z-index:0; }
  .pipeline-step.done::after { background: var(--primary); }
  .step-circle { width:32px; height:32px; border-radius:50%; border:2px solid var(--border); background:var(--surface); display:flex; align-items:center; justify-content:center; z-index:1; font-size:12px; font-weight:700; position:relative; }
  .step-circle.done { border-color:var(--primary); background:var(--primary-glow); color:var(--primary); }
  .step-circle.active { border-color:var(--yellow); background:#eab30822; color:var(--yellow); animation:pulse 1s infinite; }
  .step-label { font-size:10px; color:var(--muted); margin-top:6px; text-align:center; }
`

function ServiceHealth() {
  const [health, setHealth] = useState(null)
  useEffect(() => {
    const check = () => axios.get(`${API}/health`, { timeout: 5000 })
      .then(r => setHealth(r.data)).catch(() => setHealth(null))
    check()
    const t = setInterval(check, 10000)
    return () => clearInterval(t)
  }, [])

  const services = [
    { key: 'architect', label: 'Architect Agent', port: 8001, icon: Brain },
    { key: 'codegen',   label: 'Code Generator',  port: 8002, icon: Code2 },
    { key: 'rag',       label: 'RAG Pipeline',     port: 8003, icon: Database },
    { key: 'trainer',   label: 'Model Trainer',    port: 8004, icon: Cpu },
  ]

  return (
    <div className="card">
      <div className="section-label">Service Health</div>
      {services.map(({ key, label, port, icon: Icon }) => {
        const status = health?.services?.[key]
        return (
          <div key={key} className="service-row">
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <Icon size={16} color="var(--muted)" />
              <div>
                <div style={{ fontSize: 14, fontWeight: 500 }}>{label}</div>
                <div style={{ fontSize: 11, color: 'var(--muted)', fontFamily: 'JetBrains Mono' }}>:{port}</div>
              </div>
            </div>
            <span className={`badge ${status === 'ok' ? 'badge-green' : status ? 'badge-yellow' : 'badge-red'}`}>
              <span className={`dot ${status === 'ok' ? 'dot-green' : status ? 'dot-yellow' : 'dot-red'}`} />
              {status || 'checking…'}
            </span>
          </div>
        )
      })}
      {health && (
        <div style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between', fontSize: 12 }}>
          <span style={{ color: 'var(--muted)' }}>Overall</span>
          <span className={`badge ${health.status === 'ok' ? 'badge-green' : 'badge-yellow'}`}>{health.status}</span>
        </div>
      )}
    </div>
  )
}

function PipelineRunner({ onResult }) {
  const [idea, setIdea] = useState('fraud detection system for fintech transactions')
  const [scale, setScale] = useState('medium')
  const [running, setRunning] = useState(false)
  const [logs, setLogs] = useState([])
  const [step, setStep] = useState(-1)

  const steps = ['Architect', 'CodeGen', 'RAG Ingest', 'Training', 'Done']

  const addLog = (msg, type = 'log-line') =>
    setLogs(l => [...l, { msg, type, ts: new Date().toLocaleTimeString() }])

  const run = async () => {
    setRunning(true); setLogs([]); setStep(0)
    addLog('🚀 Starting AutoAI OS pipeline...', 'log-line step')
    addLog(`   Idea: "${idea}"`, 'log-line info')
    const t0 = Date.now()
    try {
      setStep(1)
      addLog('🧠 [1/4] Architect Agent designing system...', 'log-line info')
      const r = await axios.post(`${API}/api/v1/pipeline/run`,
        { idea, target_scale: scale }, { timeout: 400000 })
      const d = r.data
      setStep(4)
      addLog(`✅ Architecture: ${d.project_name}`, 'log-line success')
      addLog(`✅ Files generated: ${d.generated_files?.length || 0}`, 'log-line success')
      addLog(`✅ Training: ${d.training?.status}`, d.training?.status === 'success' ? 'log-line success' : 'log-line error')
      if (d.training?.metrics) {
        Object.entries(d.training.metrics).forEach(([k, v]) =>
          addLog(`   ${k}: ${v}`, 'log-line'))
      }
      addLog(`⏱  Total: ${d.duration_seconds}s`, 'log-line info')
      onResult && onResult(d)
    } catch (e) {
      setStep(-1)
      addLog(`❌ Error: ${e.message}`, 'log-line error')
    }
    setRunning(false)
  }

  return (
    <div className="card">
      <div className="section-label">Pipeline Runner</div>
      <div className="pipeline-steps">
        {steps.map((s, i) => (
          <div key={s} className={`pipeline-step ${step > i ? 'done' : ''}`}>
            <div className={`step-circle ${step === i ? 'active' : step > i ? 'done' : ''}`}>
              {step > i ? '✓' : i + 1}
            </div>
            <div className="step-label">{s}</div>
          </div>
        ))}
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginBottom: 16 }}>
        <label style={{ fontSize: 12, color: 'var(--muted)', fontWeight: 500 }}>IDEA</label>
        <textarea className="textarea" value={idea}
          onChange={e => setIdea(e.target.value)} rows={2} />

        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          <label style={{ fontSize: 12, color: 'var(--muted)', fontWeight: 500, whiteSpace: 'nowrap' }}>SCALE</label>
          <select className="input" style={{ width: 'auto' }}
            value={scale} onChange={e => setScale(e.target.value)}>
            <option value="small">Small</option>
            <option value="medium">Medium</option>
            <option value="large">Large</option>
          </select>
          <button className="btn btn-primary" onClick={run} disabled={running} style={{ whiteSpace: 'nowrap' }}>
            {running ? <><span className="dot dot-yellow" /> Running…</> : <><Zap size={14} /> Run Pipeline</>}
          </button>
        </div>
      </div>

      <div className="log-box">
        {logs.length === 0 && <div className="log-line" style={{ color: 'var(--muted)' }}>Waiting for pipeline run…</div>}
        {logs.map((l, i) => (
          <div key={i} className={l.type}>
            <span style={{ color: 'var(--muted)', marginRight: 8, fontSize: 10 }}>{l.ts}</span>{l.msg}
          </div>
        ))}
      </div>
    </div>
  )
}

function RAGSearch() {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)

  const search = async () => {
    if (!query.trim()) return
    setLoading(true)
    try {
      const r = await axios.post(`${API}/api/v1/rag/search`,
        { query, top_k: 4 }, { timeout: 15000 })
      setResults(r.data.results || [])
    } catch { setResults([]) }
    setLoading(false)
  }

  return (
    <div className="card">
      <div className="section-label">Knowledge Search (RAG)</div>
      <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
        <input className="input" placeholder="Search architecture knowledge…"
          value={query} onChange={e => setQuery(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && search()} />
        <button className="btn btn-ghost" onClick={search} disabled={loading}>
          <Search size={14} /> {loading ? '…' : 'Search'}
        </button>
      </div>
      {results.map((r, i) => (
        <div key={i} className="search-result">
          <div className="search-score">similarity: {r.score.toFixed(4)}</div>
          <div className="search-text">{r.text}</div>
          {r.metadata?.topic && (
            <span className="badge badge-primary" style={{ marginTop: 6 }}>{r.metadata.topic}</span>
          )}
        </div>
      ))}
      {results.length === 0 && query && !loading && (
        <div style={{ color: 'var(--muted)', fontSize: 13 }}>No results. Try seeding first.</div>
      )}
    </div>
  )
}

function MetricsPanel({ lastResult }) {
  const metrics = lastResult?.training?.metrics || {}
  const hasMetrics = Object.keys(metrics).length > 0

  return (
    <div className="card">
      <div className="section-label">Latest Run Metrics</div>
      {hasMetrics ? (
        <>
          <div className="grid4" style={{ margin: '12px 0' }}>
            {Object.entries(metrics).map(([k, v]) => (
              <div key={k} style={{ background: 'var(--surface2)', borderRadius: 8, padding: '10px 12px', border: '1px solid var(--border)' }}>
                <div style={{ fontSize: 11, color: 'var(--muted)', marginBottom: 4 }}>{k.toUpperCase()}</div>
                <div style={{ fontSize: 20, fontWeight: 700, fontFamily: 'JetBrains Mono', color: 'var(--primary)' }}>{v}</div>
              </div>
            ))}
          </div>
          <div className="divider" />
          {lastResult?.project_name && (
            <div className="result-row">
              <span className="metric-key">project</span>
              <span className="metric-val">{lastResult.project_name}</span>
            </div>
          )}
          <div className="result-row">
            <span className="metric-key">duration</span>
            <span className="metric-val">{lastResult.duration_seconds}s</span>
          </div>
          <div className="result-row">
            <span className="metric-key">status</span>
            <span className={`badge ${lastResult.training?.status === 'success' ? 'badge-green' : 'badge-red'}`}>
              {lastResult.training?.status}
            </span>
          </div>
        </>
      ) : (
        <div style={{ color: 'var(--muted)', fontSize: 13, padding: '20px 0' }}>Run the pipeline to see metrics here.</div>
      )}
    </div>
  )
}

const PAGES = [
  { id: 'pipeline', label: 'Pipeline Runner', icon: Zap },
  { id: 'health',   label: 'Service Health',  icon: Activity },
  { id: 'rag',      label: 'RAG Search',       icon: Search },
  { id: 'metrics',  label: 'Metrics',          icon: Cpu },
]

export default function App() {
  const [page, setPage] = useState('pipeline')
  const [lastResult, setLastResult] = useState(null)

  return (
    <>
      <style>{css}</style>
      <div className="app">
        <nav className="nav">
          <div className="nav-logo">
            <Zap size={20} />
            AutoAI OS
            <span className="nav-badge">v0.1</span>
          </div>
          <div style={{ marginLeft: 'auto', display: 'flex', gap: 8, fontSize: 12, color: 'var(--muted)' }}>
            <span>Gateway: localhost:8000</span>
          </div>
        </nav>
        <div className="main">
          <aside className="sidebar">
            {PAGES.map(({ id, label, icon: Icon }) => (
              <button key={id} className={`nav-item ${page === id ? 'active' : ''}`}
                onClick={() => setPage(id)}>
                <Icon size={16} /> {label}
              </button>
            ))}
            <div className="divider" />
            <div style={{ fontSize: 11, color: 'var(--muted)', padding: '4px 12px' }}>External</div>
            {[['MLflow', 5000], ['Grafana', 3001], ['Prometheus', 9090], ['MinIO', 9001], ['Qdrant', 6333]].map(([name, port]) => (
              <a key={name} href={`http://localhost:${port}`} target="_blank" rel="noreferrer"
                className="nav-item" style={{ textDecoration: 'none' }}>
                <ChevronRight size={14} /> {name} :{port}
              </a>
            ))}
          </aside>

          <main className="content">
            {page === 'pipeline' && (
              <>
                <div className="page-title">Pipeline Runner</div>
                <div className="page-sub">Give an idea — AutoAI OS builds the full ML system autonomously.</div>
                <div className="grid2">
                  <PipelineRunner onResult={setLastResult} />
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                    <ServiceHealth />
                    <MetricsPanel lastResult={lastResult} />
                  </div>
                </div>
              </>
            )}
            {page === 'health' && (
              <>
                <div className="page-title">Service Health</div>
                <div className="page-sub">Real-time status of all AutoAI OS microservices.</div>
                <div style={{ maxWidth: 480 }}><ServiceHealth /></div>
              </>
            )}
            {page === 'rag' && (
              <>
                <div className="page-title">RAG Knowledge Search</div>
                <div className="page-sub">Semantic search over the AI architecture knowledge base.</div>
                <div style={{ maxWidth: 640 }}><RAGSearch /></div>
              </>
            )}
            {page === 'metrics' && (
              <>
                <div className="page-title">Run Metrics</div>
                <div className="page-sub">Latest pipeline run results and MLflow tracking.</div>
                <div style={{ maxWidth: 560 }}><MetricsPanel lastResult={lastResult} /></div>
              </>
            )}
          </main>
        </div>
      </div>
    </>
  )
}