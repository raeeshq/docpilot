import { useRef, useState } from "react"
import { ArrowLeft, CircleAlert, Upload } from "lucide-react"

import { DocumentPreview } from "@/components/document-preview"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { formatFileSize } from "@/lib/format"

// Same limits as the backend (backend/app/api/routes/documents.py).
const FILE_TYPE_LABELS: Record<string, string> = {
  "application/pdf": "PDF",
  "image/png": "PNG",
  "image/jpeg": "JPEG",
}
const ACCEPTED_TYPES = Object.keys(FILE_TYPE_LABELS)
const MAX_FILE_SIZE = 10 * 1024 * 1024

interface UploadStepProps {
  upload: { file: File; previewUrl: string } | null
  error: string | null
  onChoose: (file: File) => void
  onProcess: () => void
  onBack: () => void
}

export function UploadStep({
  upload,
  error,
  onChoose,
  onProcess,
  onBack,
}: UploadStepProps) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [fileError, setFileError] = useState<string | null>(null)
  const shownError = fileError ?? error

  function choose(file: File | undefined) {
    if (!file) return
    if (!ACCEPTED_TYPES.includes(file.type)) {
      setFileError("Choose a PDF, PNG, or JPEG file.")
    } else if (file.size > MAX_FILE_SIZE) {
      setFileError("File is too large. The maximum size is 10 MB.")
    } else {
      setFileError(null)
      onChoose(file)
    }
  }

  const browse = () => inputRef.current?.click()

  return (
    <main className="mx-auto w-full max-w-6xl px-6 py-10">
      <Button variant="ghost" onClick={onBack} className="-ml-2.5">
        <ArrowLeft data-icon="inline-start" />
        Back
      </Button>
      <p className="mt-5 text-sm text-muted-foreground">Step 1 of 3</p>
      <h1 className="mt-1 text-2xl font-semibold tracking-tight">
        Upload a document
      </h1>
      <p className="mt-1 text-sm text-muted-foreground">
        Preview it before you continue.
      </p>

      {shownError && (
        <Alert variant="destructive" className="mt-6">
          <CircleAlert />
          <AlertDescription>{shownError}</AlertDescription>
        </Alert>
      )}

      <div className="mt-6">
        {upload ? (
          <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
            <DocumentPreview file={upload.file} url={upload.previewUrl} />
            <Card className="h-fit">
              <CardHeader>
                <CardTitle className="break-all">{upload.file.name}</CardTitle>
                <CardDescription>
                  {FILE_TYPE_LABELS[upload.file.type]} ·{" "}
                  {formatFileSize(upload.file.size)}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <Button variant="outline" className="w-full" onClick={browse}>
                  Choose a different file
                </Button>
                <p className="border-t pt-4 text-sm leading-6 text-muted-foreground">
                  Next, we'll check it against your approval rules.
                </p>
                <Button size="lg" className="w-full" onClick={onProcess}>
                  Continue
                </Button>
              </CardContent>
            </Card>
          </div>
        ) : (
          <button
            type="button"
            onClick={browse}
            onDragOver={(event) => event.preventDefault()}
            onDrop={(event) => {
              event.preventDefault()
              choose(event.dataTransfer.files[0])
            }}
            className="flex min-h-[400px] w-full flex-col items-center justify-center rounded-xl border border-dashed border-input bg-card p-10 text-center transition-colors outline-none hover:border-ring hover:bg-muted/50 focus-visible:ring-3 focus-visible:ring-ring/50"
          >
            <span className="flex size-10 items-center justify-center rounded-lg border bg-muted text-muted-foreground">
              <Upload className="size-5" aria-hidden="true" />
            </span>
            <span className="mt-4 font-medium">
              Drop an invoice or receipt here
            </span>
            <span className="mt-1 text-sm text-muted-foreground">
              or click to browse · PDF, PNG, or JPEG · maximum 10 MB
            </span>
          </button>
        )}
      </div>

      <input
        ref={inputRef}
        type="file"
        accept={ACCEPTED_TYPES.join(",")}
        className="sr-only"
        tabIndex={-1}
        onChange={(event) => {
          choose(event.target.files?.[0])
          event.target.value = ""
        }}
      />
    </main>
  )
}
