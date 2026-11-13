import { apiUrl } from "@/lib/env"
import type { DocumentResponse } from "@/lib/types"

export async function processDocument(
  file: File,
  signal: AbortSignal
): Promise<DocumentResponse> {
  const body = new FormData()
  body.append("file", file)

  let response: Response
  try {
    response = await fetch(`${apiUrl}/documents`, {
      method: "POST",
      body,
      signal,
    })
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error("Could not reach the server. Please try again.", {
        cause: error,
      })
    }
    throw error
  }

  if (!response.ok) {
    throw new Error(await errorMessage(response))
  }
  return (await response.json()) as DocumentResponse
}

async function errorMessage(response: Response): Promise<string> {
  try {
    const { detail } = (await response.json()) as { detail?: unknown }
    if (typeof detail === "string") return detail
  } catch {
    // Not a JSON error body; fall through to the generic message.
  }
  return `Processing failed (${response.status}). Please try again.`
}
