import { useState } from "react"

import { LoginForm } from "@/components/login-form"
import { SignupForm } from "@/components/signup-form"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader } from "@/components/ui/card"

const COPY = {
  login: {
    title: "Sign in",
    description: "Sign in to review your invoices and receipts.",
    prompt: "Don't have an account?",
    switchLabel: "Create one",
  },
  signup: {
    title: "Create an account",
    description: "Create an account to start reviewing documents.",
    prompt: "Already have an account?",
    switchLabel: "Sign in",
  },
} as const

export function AuthPage() {
  const [mode, setMode] = useState<"login" | "signup">("login")
  const copy = COPY[mode]

  return (
    <main className="mx-auto flex min-h-svh max-w-md items-center px-6 py-12">
      <div className="w-full">
        <Card className="gap-0 py-0">
          <CardHeader className="border-b p-8">
            <p className="text-sm font-medium text-muted-foreground">
              DocPilot
            </p>
            <h1 className="pt-2 text-2xl font-semibold tracking-tight">
              {copy.title}
            </h1>
            <p className="pt-1 text-sm leading-6 text-muted-foreground">
              {copy.description}
            </p>
          </CardHeader>
          <CardContent className="p-8">
            {/* The key resets each form's errors when switching modes */}
            {mode === "login" ? (
              <LoginForm key="login" />
            ) : (
              <SignupForm key="signup" />
            )}
          </CardContent>
        </Card>
        <p className="mt-4 text-center text-sm text-muted-foreground">
          {copy.prompt}{" "}
          <Button
            variant="link"
            className="h-auto p-0"
            onClick={() => setMode(mode === "login" ? "signup" : "login")}
          >
            {copy.switchLabel}
          </Button>
        </p>
      </div>
    </main>
  )
}
