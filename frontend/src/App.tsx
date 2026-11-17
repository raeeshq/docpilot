import { AuthPage } from "@/components/auth-page"
import { useAuth } from "@/components/auth-provider"
import { ReviewFlow } from "@/components/review-flow"

export function App() {
  const { session } = useAuth()

  // Render nothing until the stored session has loaded, so the sign-in page doesn't flash
  if (session === undefined) {
    return null
  }

  // Signing out unmounts the review flow, which discards any upload or result
  return session ? <ReviewFlow /> : <AuthPage />
}
