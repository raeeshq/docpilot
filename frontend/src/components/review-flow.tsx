import { useRef, useState } from "react"

import { AppHeader } from "@/components/app-header"
import { ProcessingStep } from "@/components/processing-step"
import { ResultStep } from "@/components/result-step"
import { UploadStep } from "@/components/upload-step"
import { WelcomePage } from "@/components/welcome-page"
import { processDocument } from "@/lib/api"
import type { DocumentResponse } from "@/lib/types"

type View = "welcome" | "upload" | "processing" | "result"

interface Upload {
  file: File
  previewUrl: string
}

export function ReviewFlow() {
  const [view, setView] = useState<View>("welcome")
  const [upload, setUpload] = useState<Upload | null>(null)
  const [result, setResult] = useState<DocumentResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const requestRef = useRef<AbortController | null>(null)

  function replaceUpload(next: Upload | null) {
    if (upload) URL.revokeObjectURL(upload.previewUrl)
    setUpload(next)
  }

  function reset(nextView: View) {
    requestRef.current?.abort()
    replaceUpload(null)
    setResult(null)
    setError(null)
    setView(nextView)
  }

  function chooseFile(file: File) {
    replaceUpload({ file, previewUrl: URL.createObjectURL(file) })
    setError(null)
  }

  async function process() {
    if (!upload) return
    const controller = new AbortController()
    requestRef.current = controller
    setError(null)
    setView("processing")
    try {
      setResult(await processDocument(upload.file, controller.signal))
      setView("result")
    } catch (reason) {
      if (controller.signal.aborted) return
      setError(reason instanceof Error ? reason.message : "Processing failed.")
      setView("upload")
    }
  }

  return (
    <div className="flex min-h-svh flex-col">
      <AppHeader
        onHome={() => reset("welcome")}
        onNewDocument={
          view === "processing" || view === "result"
            ? () => reset("upload")
            : undefined
        }
      />

      {view === "welcome" && <WelcomePage onStart={() => reset("upload")} />}
      {view === "upload" && (
        <UploadStep
          upload={upload}
          error={error}
          onChoose={chooseFile}
          onProcess={() => void process()}
          onBack={() => reset("welcome")}
        />
      )}
      {view === "processing" && upload && (
        <ProcessingStep filename={upload.file.name} />
      )}
      {view === "result" && upload && result && (
        <ResultStep
          upload={upload}
          result={result}
          onReset={() => reset("upload")}
        />
      )}
    </div>
  )
}
