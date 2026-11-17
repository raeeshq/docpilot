import { useAuth } from "@/components/auth-provider"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader } from "@/components/ui/card"
import { supabase } from "@/lib/supabase"

const STEPS = [
  ["Upload a document", "Choose an invoice or receipt and check the preview."],
  [
    "Run the pipeline",
    "Classify the document, extract its fields, and check them against the approval rules.",
  ],
  [
    "Review the result",
    "See the decision, the extracted fields, and any issues that need a person.",
  ],
] as const

export function WelcomePage({ onStart }: { onStart: () => void }) {
  const { session } = useAuth()

  return (
    <main className="mx-auto flex min-h-svh max-w-3xl flex-col justify-center px-6 py-12">
      <Card className="w-full gap-0 py-0">
        <CardHeader className="border-b p-8 sm:p-10">
          <p className="text-sm font-medium text-muted-foreground">DocPilot</p>
          <h1 className="pt-2 text-3xl font-semibold tracking-tight">
            Document review
          </h1>
          <p className="max-w-xl pt-1 text-base leading-7 text-muted-foreground">
            Upload an invoice or receipt, run it through the review pipeline,
            and see whether it can be approved automatically.
          </p>
          <div className="pt-5">
            <Button size="lg" onClick={onStart}>
              Review a document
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
      <p className="mt-4 text-center text-sm text-muted-foreground">
        Signed in as{" "}
        <span className="font-medium text-foreground">
          {session?.user.email}
        </span>{" "}
        ·{" "}
        <Button
          variant="link"
          className="h-auto p-0 text-muted-foreground hover:text-foreground"
          onClick={() => void supabase.auth.signOut()}
        >
          Sign out
        </Button>
      </p>
    </main>
  )
}
