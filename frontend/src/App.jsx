import { useState } from 'react'
import Chat from './components/Chat'
import Dashboard from './components/Dashboard'
import './App.css'

function App() {
  const [page, setPage] = useState('chat')

  return (
    <div className="site-shell">
      <div className="background-orb background-orb-one" />
      <div className="background-orb background-orb-two" />

      <div className="app">
        <header className="app-header">
          <div className="brand">
            <div className="brand-logo">
              <span>P</span>
            </div>

            <div className="brand-text">
              <h1>Plannly</h1>
              <p>Intelligent Support</p>
            </div>
          </div>

          <div className="system-status">
            <span className="system-status-dot" />
            System online
          </div>
        </header>

        <div className="workspace-heading">
          <div>
            <span className="eyebrow">SUPPORT SYSTEM</span>
            <h2>Customer Support Workspace</h2>
            <p>
              Documentation-grounded answers with intelligent
              human handoff.
            </p>
          </div>
        </div>

        <nav className="navigation">
          <button
            className={page === 'chat' ? 'active' : ''}
            onClick={() => setPage('chat')}
          >
            <span className="nav-icon">✦</span>

            <span>
              <strong>Support Chat</strong>
              <small>Talk to the assistant</small>
            </span>
          </button>

          <button
            className={page === 'dashboard' ? 'active' : ''}
            onClick={() => setPage('dashboard')}
          >
            <span className="nav-icon">▦</span>

            <span>
              <strong>Evaluation</strong>
              <small>Quality & performance</small>
            </span>
          </button>
        </nav>

        <div className="page-content" key={page}>
          {page === 'chat' ? <Chat /> : <Dashboard />}
        </div>

        <footer className="app-footer">
          <span>Plannly Support System</span>

          <span className="footer-divider">•</span>

          <span>Powered by retrieval-augmented generation</span>
        </footer>
      </div>
    </div>
  )
}

export default App