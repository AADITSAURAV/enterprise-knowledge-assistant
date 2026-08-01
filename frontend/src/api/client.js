const API_BASE = 'http://localhost:8000'

export async function sendMessage(question, conversationId) {
  const response = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, conversation_id: conversationId ?? null }),
  })

  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(body.detail || `Request failed (${response.status})`)
  }

  return response.json()
}

export async function streamMessage(question, conversationId, onStep) {
  const response = await fetch(`${API_BASE}/chat/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, conversation_id: conversationId ?? null }),
  })

  if (!response.ok || !response.body) {
    throw new Error(`Request failed (${response.status})`)
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  let finalResult = null

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const chunks = buffer.split('\n\n')
    buffer = chunks.pop() ?? ''

    for (const chunk of chunks) {
      const line = chunk.trim()
      if (!line.startsWith('data: ')) continue
      const payload = JSON.parse(line.slice(6))

      if (payload.type === 'step') {
        onStep(payload)
      } else if (payload.type === 'final') {
        finalResult = payload
      } else if (payload.type === 'error') {
        throw new Error(payload.detail)
      }
    }
  }

  if (!finalResult) {
    throw new Error('Stream ended without a final response')
  }
  return finalResult
}
