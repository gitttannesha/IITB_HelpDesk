import { useEffect, useState } from 'react'
import CreateTicket from './CreateTicket'
import TicketDetail from './TicketDetail'

const CATEGORIES = ['Software Installation', 'Account Access', 'Learning Portal', 'Other Software Issues']
const STATUSES = ['Open', 'In Progress', 'Resolved']

export default function App() {
  const [tickets, setTickets] = useState([])
  const [status, setStatus] = useState('')
  const [category, setCategory] = useState('')
  const [error, setError] = useState('')
  const [reload, setReload] = useState(0)
  const [selected, setSelected] = useState(null) // id of the open request

  useEffect(() => {
    let outdated = false
    const params = new URLSearchParams()
    if (status) params.set('status', status)
    if (category) params.set('category', category)

    fetch(`/api/tickets?${params}`)
      .then((response) => {
        if (!response.ok) throw new Error()
        return response.json()
      })
      .then((data) => {
        if (outdated) return
        setTickets(data)
        setError('')
      })
      .catch(() => {
        if (!outdated) setError('Could not load requests. Is the API running?')
      })

    return () => { outdated = true }
  }, [status, category, reload])

  const refresh = () => setReload((n) => n + 1)

  return (
    <div id="top">
      <nav>
        <a className="brand" href="#top">Campus Helpdesk</a>
        <div>
          <a href="#top">Home</a>
          <a href="#report">Report a problem</a>
          <a href="#requests">All requests</a>
        </div>
      </nav>

      <p className="how">
        <strong>How it works:</strong> Report a problem (Open) → Support starts work (In Progress)
        → Fixed with a note (Resolved)
      </p>

      <main>
        <CreateTicket categories={CATEGORIES} onCreated={refresh} />

        <section id="requests">
          <h2>All requests</h2>
          <div className="filters">
            <select aria-label="Status" value={status} onChange={(e) => setStatus(e.target.value)}>
              <option value="">All statuses</option>
              {STATUSES.map((s) => <option key={s}>{s}</option>)}
            </select>
            <select aria-label="Category" value={category} onChange={(e) => setCategory(e.target.value)}>
              <option value="">All categories</option>
              {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
            </select>
          </div>

          {error && <p role="alert">{error}</p>}
          {!error && tickets.length === 0 && <p>No requests found.</p>}

          <ul className="tickets">
            {tickets.map((t) => {
              const open = selected === t.id
              return (
                <li key={t.id}>
                  <button className="row" aria-expanded={open} onClick={() => setSelected(open ? null : t.id)}>
                    <span className="box id">#{t.id}</span>
                    <span className="box title">{t.title}</span>
                    <span className="box date">{t.created_at.slice(0, 10)}</span>
                    <span className={`box status ${t.status.replace(' ', '-')}`}>{t.status}</span>
                    <span aria-hidden="true">{open ? '▴' : '▾'}</span>
                  </button>
                  {open && <TicketDetail id={t.id} onChanged={refresh} />}
                </li>
              )
            })}
          </ul>
        </section>
      </main>
    </div>
  )
}