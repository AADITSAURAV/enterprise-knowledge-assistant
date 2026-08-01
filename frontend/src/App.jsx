import { useState, useRef, useEffect } from 'react'
import { Send, Loader2 } from 'lucide-react'
import { streamMessage } from './api/client'
import ChatMessage from './components/ChatMessage'
import AgentTrace from './components/AgentTrace'

export default function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [conversationId, setConversationId] = useState(null)
  const [loading, setLoading] = useState(false)
  const [currentSteps, setCurrentSteps] = useState([])
  const [error, setError] = useState(null)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, currentSteps])

  async function handleSubmit(e) {
    e.preventDefault()
    const question = input.trim()
    if (!question || loading) return

    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setInput('')
    setLoading(true)
    setCurrentSteps([])
    setError(null)

    try {
      const result = await streamMessage(question, conversationId, (step) => {
        setCurrentSteps((prev) => [...prev, step])
      })
      setConversationId(result.conversation_id)
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: result.answer,
          sources: result.sources,
          trace: currentSteps.concat(),
        },
      ])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
      setCurrentSteps([])
    }
  }

  return (
    <div className="min-h-screen bg-console-base text-console-text font-body flex flex-col">
      <header className="border-b border-console-border px-6 py-4">
        <h1 className="font-display font-bold text-xl text-console-accent">
          Enterprise Knowledge Assistant
        </h1>
        <p className="text-console-muted text-sm">
          Answers cited and verified against company documents
        </p>
      </header>

      <main className="flex-1 overflow-y-auto px-6 py-6 flex flex-col gap-4 max-w-4xl w-full mx-auto">
        {messages.length === 0 && (
          <p className="text-console-muted text-sm">
            Ask about HR policies, security procedures, or cloud infrastructure.
          </p>
        )}

        {messages.map((msg, i) => (
          <div key={i} className="flex flex-col gap-2">
            {msg.role === 'assistant' && msg.trace && msg.trace.length > 0 && (
              <AgentTrace steps={msg.trace} active={false} />
            )}
            <ChatMessage role={msg.role} content={msg.content} sources={msg.sources} />
          </div>
        ))}

        {loading && (
          <div className="flex flex-col gap-2">
            <AgentTrace steps={currentSteps} active={true} />
          </div>
        )}

        {error && (
          <div className="text-red-400 text-sm bg-red-950/30 border border-red-900 rounded px-3 py-2">
            {error}
          </div>
        )}

        <div ref={bottomRef} />
      </main>

      <form onSubmit={handleSubmit} className="border-t border-console-border p-4">
        <div className="max-w-4xl mx-auto flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a question..."
            className="flex-1 bg-console-surface border border-console-border rounded px-4 py-2 text-console-text placeholder:text-console-muted focus:outline-none focus:border-console-accent"
          />
          <button
            type="submit"
            disabled={loading}
            className="bg-console-accent text-console-base px-4 py-2 rounded font-medium disabled:opacity-50 flex items-center gap-2"
          >
            {loading ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
            Send
          </button>
        </div>
      </form>
    </div>
  )
}
