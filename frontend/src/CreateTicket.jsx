import { useState } from 'react'

export default function CreateTicket({ categories, onCreated }) {
  const [message, setMessage] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    const form = event.target
    const ticket = Object.fromEntries(new FormData(form))

    try {
      const response = await fetch('/api/tickets', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(ticket),
      })
      if (!response.ok) {
        setMessage(response.status === 422
          ? 'Please fill in every field with a valid email.'
          : 'Could not submit your report.')
        return
      }
      form.reset()
      setMessage('Report submitted.')
      onCreated()
    } catch {
      setMessage('Could not reach the API.')
    }
  }

  return (
    <form id="report" onSubmit={handleSubmit}>
      <h2>Report a problem</h2>
      <label>What’s the problem?
        <input name="title" placeholder="Short summary" maxLength={140} required />
      </label>
      <label>Description
        <textarea name="description" placeholder="What happened?" rows={4} required />
      </label>
      <label>Category
        <select name="category" required defaultValue="">
          <option value="" disabled>Choose a category</option>
          {categories.map((c) => <option key={c}>{c}</option>)}
        </select>
      </label>
      <label>Your email
        <input name="requester_email" type="email" placeholder="name@example.com" required />
      </label>
      <button className="primary">Submit report</button>
      <p role="status">{message}</p>
    </form>
  )
}