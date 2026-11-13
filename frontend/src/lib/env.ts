const apiUrlSetting = import.meta.env.VITE_API_URL

if (!apiUrlSetting) {
  throw new Error("VITE_API_URL is not set")
}

export const apiUrl = apiUrlSetting.replace(/\/+$/, "")
