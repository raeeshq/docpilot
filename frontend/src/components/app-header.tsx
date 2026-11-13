import { Button } from "@/components/ui/button"

interface AppHeaderProps {
  onHome: () => void
  onNewDocument: () => void
}

export function AppHeader({ onHome, onNewDocument }: AppHeaderProps) {
  return (
    <header className="border-b bg-card">
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-6 py-3">
        <button type="button" onClick={onHome} className="text-left">
          <p className="font-semibold">DocPilot</p>
          <p className="text-xs text-muted-foreground">
            Invoice and receipt review
          </p>
        </button>
        <Button onClick={onNewDocument}>New document</Button>
      </div>
    </header>
  )
}
