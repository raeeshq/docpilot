import { LogOut } from "lucide-react"

import { useAuth } from "@/components/auth-provider"
import { Button } from "@/components/ui/button"
import { supabase } from "@/lib/supabase"

interface AppHeaderProps {
  onHome: () => void
  onNewDocument: () => void
}

export function AppHeader({ onHome, onNewDocument }: AppHeaderProps) {
  const { session } = useAuth()

  return (
    <header className="border-b bg-card">
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-6 py-3">
        <button type="button" onClick={onHome} className="text-left">
          <p className="font-semibold">DocPilot</p>
          <p className="text-xs text-muted-foreground">
            Invoice and receipt review
          </p>
        </button>
        <div className="flex min-w-0 items-center gap-2">
          <span className="hidden truncate text-sm text-muted-foreground sm:block">
            {session?.user.email}
          </span>
          <Button variant="ghost" onClick={() => void supabase.auth.signOut()}>
            <LogOut data-icon="inline-start" />
            Sign out
          </Button>
          <Button onClick={onNewDocument}>New document</Button>
        </div>
      </div>
    </header>
  )
}
