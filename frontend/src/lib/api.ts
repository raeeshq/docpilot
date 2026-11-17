import { apiUrl } from "@/lib/env"
import { supabase } from "@/lib/supabase"
import type { DocumentResponse } from "@/lib/types"

const SESSION_EXPIRED_MESSAGE = "Your session expired. Please sign in again."

export async function processDocument(
  file: File,
  signal: AbortSignal
): Promise<DocumentResponse> {
  const body = new FormData()
  body.append("file", file)

  // getSession refreshes the access token first if it has expired
  const { data } = await supabase.auth.getSession()
  if (!data.session) {
    throw new Error(SESSION_EXPIRED_MESSAGE)
  }

  let response: Response
  try {
    response = await fetch(`${apiUrl}/documents`, {
      method: "POST",
      headers: { Authorization: `Bearer ${data.session.access_token}` },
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

  if (response.status === 401) {
    throw new Error(SESSION_EXPIRED_MESSAGE)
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
