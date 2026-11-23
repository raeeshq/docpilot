import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader } from "@/components/ui/card"

const STEPS = [
  ["Upload", "Add an invoice or receipt."],
  ["Check", "DocPilot reads it and applies your approval rules."],
  ["Result", "See if it's approved or needs review."],
] as const

export function WelcomePage({ onStart }: { onStart: () => void }) {
  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col justify-center px-6 py-12">
      <Card className="w-full gap-0 py-0">
        <CardHeader className="border-b p-8 sm:p-10">
          <p className="text-sm font-medium text-muted-foreground">DocPilot</p>
          <h1 className="pt-2 text-3xl font-semibold tracking-tight">
            Review invoices and receipts
          </h1>
          <p className="max-w-xl pt-1 text-base leading-7 text-muted-foreground">
            Upload a document to see if it can be approved.
          </p>
          <div className="pt-5">
            <Button size="lg" onClick={onStart}>
              Upload a document
            </Button>
          </div>
        </CardHeader>
        <CardContent className="p-8 sm:p-10">
          <h2 className="text-sm font-medium">How it works</h2>
          <ol className="mt-5 divide-y">
            {STEPS.map(([title, description], index) => (
              <li
                key={title}
                className="grid gap-2 py-4 first:pt-0 last:pb-0 sm:grid-cols-[32px_160px_1fr] sm:items-start"
              >
                <span className="flex size-7 items-center justify-center rounded-md bg-muted text-xs font-medium">
                  {index + 1}
                </span>
                <span className="text-sm font-medium">{title}</span>
                <span className="text-sm leading-6 text-muted-foreground">
                  {description}
                </span>
              </li>
            ))}
          </ol>
        </CardContent>
      </Card>
    </main>
  )
}
