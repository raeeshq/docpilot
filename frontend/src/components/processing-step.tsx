import { useEffect, useState } from "react"
import { Check, LoaderCircle } from "lucide-react"

import { Card } from "@/components/ui/card"
import { cn } from "@/lib/utils"

// The backend runs these in one request, so progress is estimated from elapsed time.
const STEPS = [
  {
    title: "Classify document",
    description: "Checking whether the upload is an invoice or a receipt.",
    startsAtMs: 0,
  },
  {
    title: "Extract fields",
    description: "Reading the vendor, dates, amounts, and currency.",
    startsAtMs: 2500,
  },
  {
    title: "Validate against rules",
    description:
      "Checking vendors, dates, approval limits, and expense policy.",
    startsAtMs: 7000,
  },
]
const LAST_STEP_STARTS_AT_MS = STEPS[STEPS.length - 1].startsAtMs

export function ProcessingStep({ filename }: { filename: string }) {
  const [elapsedMs, setElapsedMs] = useState(0)

  useEffect(() => {
    const startedAt = Date.now()
    const timer = window.setInterval(() => {
      const elapsed = Date.now() - startedAt
      setElapsedMs(elapsed)
      if (elapsed >= LAST_STEP_STARTS_AT_MS) window.clearInterval(timer)
    }, 250)
    return () => window.clearInterval(timer)
  }, [])

  const activeIndex = STEPS.findLastIndex(
    (step) => elapsedMs >= step.startsAtMs
  )

  return (
    <main className="mx-auto flex min-h-[70vh] max-w-2xl items-center px-6 py-12 text-center">
      <Card className="w-full p-8 sm:p-10">
        <LoaderCircle
          className="mx-auto size-9 animate-spin text-muted-foreground"
          aria-hidden="true"
        />
        <p className="mt-4 text-sm text-muted-foreground">Step 2 of 3</p>
        <h1 className="mt-1 text-2xl font-semibold tracking-tight">
          Processing document
        </h1>
        <p className="mx-auto mt-2 max-w-lg text-sm leading-6 text-muted-foreground">
          Running the review pipeline for{" "}
          <span className="font-medium break-all text-foreground">
            {filename}
          </span>
          .
        </p>

        <ol
          className="mx-auto mt-8 w-full max-w-lg space-y-2 text-left"
          aria-label="Processing progress"
        >
          {STEPS.map((step, index) => {
            const completed = index < activeIndex
            const active = index === activeIndex
            return (
              <li
                key={step.title}
                className={cn(
                  "flex gap-4 rounded-lg border p-4 transition-colors",
                  active ? "border-ring/50 bg-muted/50" : "bg-card"
                )}
              >
                <span
                  className={cn(
                    "mt-0.5 flex size-7 shrink-0 items-center justify-center rounded-full text-xs font-medium",
                    completed && "bg-primary text-primary-foreground",
                    active && "border bg-card",
                    !completed && !active && "bg-muted text-muted-foreground"
                  )}
                >
                  {completed ? (
                    <Check className="size-3.5" aria-hidden="true" />
                  ) : active ? (
                    <LoaderCircle
                      className="size-3.5 animate-spin"
                      aria-hidden="true"
                    />
                  ) : (
                    index + 1
                  )}
                </span>
                <div>
                  <p
                    className={cn(
                      "text-sm font-medium",
                      !completed && !active && "text-muted-foreground"
                    )}
                  >
                    {step.title}
                  </p>
                  <p className="mt-1 text-sm leading-5 text-muted-foreground">
                    {step.description}
                  </p>
                </div>
              </li>
            )
          })}
        </ol>

        <p aria-live="polite" className="mt-6 text-xs text-muted-foreground">
          Current step: {STEPS[activeIndex].title}
        </p>
      </Card>
    </main>
  )
}
