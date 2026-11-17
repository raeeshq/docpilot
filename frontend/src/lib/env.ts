function required(name: string, value: string | undefined): string {
  if (!value) {
    throw new Error(`${name} is not set`)
  }
  return value
}

export const apiUrl = required(
  "VITE_API_URL",
  import.meta.env.VITE_API_URL
).replace(/\/+$/, "")

export const supabaseUrl = required(
  "VITE_SUPABASE_URL",
  import.meta.env.VITE_SUPABASE_URL
)

export const supabasePublishableKey = required(
  "VITE_SUPABASE_PUBLISHABLE_KEY",
  import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY
)
