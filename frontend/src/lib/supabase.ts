import { createClient } from "@supabase/supabase-js"

import { supabasePublishableKey, supabaseUrl } from "@/lib/env"

// Used only for sign-in; the app's data goes through the backend API
export const supabase = createClient(supabaseUrl, supabasePublishableKey)
