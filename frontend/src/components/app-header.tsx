import { AccountMenu } from "@/components/account-menu"
import { Button } from "@/components/ui/button"

interface AppHeaderProps {
  onHome: () => void
  // Omitted on the welcome and upload pages, which already start a new document
  onNewDocument?: () => void
}

export function AppHeader({ onHome, onNewDocument }: AppHeaderProps) {
  return (
    <header className="border-b bg-card">
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-6 py-3">
        <button type="button" onClick={onHome} className="text-left">
          <p className="font-semibold">DocPilot</p>
          <p className="text-xs text-muted-foreground">Invoices and receipts</p>
        </button>
        <div className="flex items-center gap-3">
          {onNewDocument && (
            <Button onClick={onNewDocument}>New document</Button>
          )}
          <AccountMenu />
        </div>
      </div>
    </header>
  )
}
