import { CircleAlert, CircleCheck, TriangleAlert } from "lucide-react"

import { DocumentPreview } from "@/components/document-preview"
import { ExtractedFields } from "@/components/extracted-fields"
import { ValidationChecks } from "@/components/validation-checks"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardAction, CardContent, CardHeader } from "@/components/ui/card"
import { formatLabel } from "@/lib/format"
import type { DocumentResponse } from "@/lib/types"

interface ResultStepProps {
  upload: { file: File; previewUrl: string }
  result: DocumentResponse
  onReset: () => void
}

function outcome(result: DocumentResponse) {
  switch (result.document_type) {
    case "other":
      return {
        variant: "warning",
        badge: "Not processed",
        title: "Unsupported document",
        description: result.message,
      } as const
    case "unreadable":
      return {
        variant: "destructive",
        badge: "Not processed",
        title: "Unreadable document",
        description: result.message,
      } as const
  }

  const count = result.validation.issues.length
  return result.validation.decision === "approved"
    ? ({
        variant: "success",
        badge: "Approved",
        title: "Approved automatically",
        description: "All automatic checks passed.",
      } as const)
    : ({
        variant: "warning",
        badge: "Needs review",
        title: "Needs review",
        description: `${count} ${count === 1 ? "issue" : "issues"} found by the automatic checks. A person should review this ${result.document_type}.`,
      } as const)
}

function documentName(result: DocumentResponse): string {
  switch (result.document_type) {
    case "invoice":
      return result.extraction.vendor_name ?? "Unknown vendor"
    case "receipt":
      return result.extraction.merchant_name ?? "Unknown merchant"
    default:
      return "Document not processed"
  }
}

const OUTCOME_ICONS = {
  success: CircleCheck,
  warning: TriangleAlert,
  destructive: CircleAlert,
}

export function ResultStep({ upload, result, onReset }: ResultStepProps) {
  const { variant, badge, title, description } = outcome(result)
  const OutcomeIcon = OUTCOME_ICONS[variant]
  const processed =
    result.document_type === "invoice" || result.document_type === "receipt"

  return (
    <main className="mx-auto max-w-6xl px-6 py-10">
      <p className="text-sm text-muted-foreground">Step 3 of 3</p>
      <h1 className="mt-1 text-2xl font-semibold tracking-tight">
        Review the result
      </h1>
      <p className="mt-1 text-sm text-muted-foreground">
        Compare the extracted fields with the original document.
      </p>

      <div className="mt-6 grid items-start gap-6 lg:grid-cols-2">
        <DocumentPreview
          file={upload.file}
          url={upload.previewUrl}
          className="lg:sticky lg:top-6"
        />

        <Card className="gap-0 py-0">
          <CardHeader className="border-b px-6 py-4">
            <div className="flex flex-wrap items-center gap-2">
              <p className="text-sm break-all text-muted-foreground">
                {upload.file.name}
              </p>
              {processed && (
                <Badge variant="secondary">
                  {formatLabel(result.document_type)}
                </Badge>
              )}
              {result.document_type === "receipt" &&
                result.extraction.category && (
                  <Badge variant="secondary">
                    {formatLabel(result.extraction.category)}
                  </Badge>
                )}
            </div>
            <h2 className="mt-1 text-lg font-semibold">
              {documentName(result)}
            </h2>
            <CardAction>
              <Badge variant={variant}>{badge}</Badge>
            </CardAction>
          </CardHeader>

          <CardContent className="space-y-8 p-6">
            <Alert variant={variant}>
              <OutcomeIcon />
              <AlertTitle>{title}</AlertTitle>
              <AlertDescription>{description}</AlertDescription>
            </Alert>

            {processed ? (
              <>
                <ExtractedFields document={result} />
                <ValidationChecks document={result} />
              </>
            ) : (
              <Button variant="outline" onClick={onReset}>
                Try another document
              </Button>
            )}
          </CardContent>
        </Card>
      </div>
    </main>
  )
}
