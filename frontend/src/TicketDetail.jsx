import { useEffect, useState } from 'react'

export default function TicketDetail({ id, onChanged }) {
  const [ticket, setTicket] = useState(null)
  const [note, setNote] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    fetch(`/api/tickets/${id}`)
      .then((response) => {
        if (!response.ok) throw new Error()
        return response.json()
      })
      .then(setTicket)
      .catch(() => setMessage('Could not load this request.'))
  }, [id])

  async function changeStatus(status) {
    setMessage('')
    try {
      const response = await fetch(`/api/tickets/${id}/status`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status, resolution_note: note }),
      })
      if (!response.ok) {
        const body = await response.json()
        setMessage(typeof body.detail === 'string' ? body.detail : 'Request was not accepted.')
        return
      }
      setTicket(await response.json())
      onChanged()
    } catch {
      setMessage('Could not reach the API.')
    }
  }

  if (!ticket) return <p className="details">{message || 'Loading...'}</p>

  return (
    <div className="details">
      <p>{ticket.description}</p>
      <p className="meta">{ticket.category}, reported by {ticket.requester_email}</p>

      {ticket.status === 'Open' && (
        <button className="primary" onClick={() => changeStatus('In Progress')}>Start progress</button>
      )}
      {ticket.status === 'In Progress' && (
        <>
          <label>Resolution note
            <textarea value={note} onChange={(e) => setNote(e.target.value)} />
          </label>
          <button className="primary" onClick={() => changeStatus('Resolved')}>Resolve</button>
        </>
      )}
      {message && <p role="alert">{message}</p>}

      <h3>History</h3>
      {ticket.history.length === 0 && <p className="meta">No status changes yet.</p>}
      <ul>
        {ticket.history.map((h) => (
          <li key={h.changed_at}>
            {h.changed_at.slice(0, 16)}: {h.from_status} → {h.to_status}
            {h.resolution_note && <><br />Note: {h.resolution_note}</>}
          </li>
        ))}
      </ul>
    </div>
  )
}