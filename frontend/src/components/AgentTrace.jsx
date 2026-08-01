import { CheckCircle2, Loader2, Circle } from 'lucide-react'

const STAGES = [
  { key: 'planner', label: 'Planner' },
  { key: 'retriever', label: 'Retriever' },
  { key: 'summarizer', label: 'Summarizer' },
  { key: 'fact_checker', label: 'Fact Checker' },
  { key: 'generator', label: 'Generator' },
]

export default function AgentTrace({ steps, active }) {
  const completedKeys = new Set(steps.map((s) => s.agent))
  const nextPendingIndex = STAGES.findIndex((s) => !completedKeys.has(s.key))

  return (
    <div className="bg-console-surface border border-console-border rounded-lg px-4 py-3 font-mono text-xs">
      {STAGES.map((stage, i) => {
        const completedStep = steps.find((s) => s.agent === stage.key)
        const isRunning = active && i === nextPendingIndex
        const isLast = i === STAGES.length - 1

        return (
          <div key={stage.key} className="flex gap-3">
            <div className="flex flex-col items-center">
              {completedStep ? (
                <CheckCircle2 size={14} className="text-console-green shrink-0" />
              ) : isRunning ? (
                <Loader2 size={14} className="text-console-amber animate-spin shrink-0" />
              ) : (
                <Circle size={14} className="text-console-border shrink-0" />
              )}
              {!isLast && (
                <div
                  className={`w-px flex-1 my-1 ${completedStep ? 'bg-console-green' : 'bg-console-border'}`}
                />
              )}
            </div>
            <div className={isLast ? 'pb-0' : 'pb-3'}>
              <div
                className={
                  completedStep
                    ? 'text-console-text'
                    : isRunning
                    ? 'text-console-amber'
                    : 'text-console-muted'
                }
              >
                {stage.label}
              </div>
              {completedStep && (
                <div className="text-console-muted mt-0.5">{completedStep.detail}</div>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}
