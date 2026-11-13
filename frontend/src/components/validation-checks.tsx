import { TriangleAlert } from "lucide-react"

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { FIELD_LABELS, formatLabel } from "@/lib/format"
import type { ProcessedDocument } from "@/lib/types"

export function ValidationChecks({
  document,
}: {
  document: ProcessedDocument
}) {
  const { issues } = document.validation

  return (
    <section className="border-t pt-7">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="text-base font-semibold">Automatic checks</h3>
          <p className="mt-1 text-sm text-muted-foreground">
            Rules that decide whether this {document.document_type} can be
            approved automatically.
          </p>
        </div>
        <Badge variant={issues.length ? "warning" : "success"}>
          {issues.length} {issues.length === 1 ? "issue" : "issues"}
        </Badge>
      </div>

      {issues.length ? (
        <ul className="mt-4 space-y-2">
          {issues.map((issue) => (
            <li key={`${issue.type}-${issue.field}`}>
              <Alert variant="warning">
                <TriangleAlert />
                <AlertTitle>
                  {FIELD_LABELS[issue.field] ?? formatLabel(issue.field)}
                </AlertTitle>
                <AlertDescription>{issue.message}</AlertDescription>
              </Alert>
            </li>
          ))}
        </ul>
      ) : (
        <p className="mt-4 text-sm text-muted-foreground">No issues found.</p>
      )}
    </section>
  )
}
