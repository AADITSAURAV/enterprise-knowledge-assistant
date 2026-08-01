import { FileText } from 'lucide-react'

export default function ChatMessage({ role, content, sources }) {
  const isUser = role === 'user'

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-2xl rounded-lg px-4 py-3 ${
          isUser
            ? 'bg-console-accent text-console-base'
            : 'bg-console-surface border border-console-border text-console-text'
        }`}
      >
        <p className="whitespace-pre-wrap leading-relaxed">{content}</p>

        {sources && sources.length > 0 && (
          <div className="mt-3 pt-3 border-t border-console-border/50 flex flex-wrap gap-2">
            {sources.map((source) => (
              <span
                key={source.filename}
                className="inline-flex items-center gap-1 text-xs font-mono px-2 py-1 rounded bg-console-base border border-console-border text-console-accent"
              >
                <FileText size={12} />
                {source.filename}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
