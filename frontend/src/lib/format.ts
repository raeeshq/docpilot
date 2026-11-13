export const FIELD_LABELS: Record<string, string> = {
  vendor_name: "Vendor",
  invoice_number: "Invoice number",
  invoice_date: "Invoice date",
  due_date: "Due date",
  merchant_name: "Merchant",
  receipt_date: "Receipt date",
  total_amount: "Total",
  currency: "Currency",
  category: "Category",
}

export function formatLabel(value: string): string {
  const text = value.replaceAll("_", " ")
  return text.charAt(0).toUpperCase() + text.slice(1)
}

export function formatAmount(amount: string, currency: string | null): string {
  const number = Number(amount)
  if (currency && Number.isFinite(number)) {
    try {
      return new Intl.NumberFormat(undefined, {
        style: "currency",
        currency,
      }).format(number)
    } catch {
      // Unknown currency code; fall back to the raw values.
    }
  }
  return [currency, amount].filter(Boolean).join(" ")
}

export function formatDate(isoDate: string): string {
  const [year, month, day] = isoDate.split("-").map(Number)
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(
    new Date(year, month - 1, day)
  )
}

export function formatFileSize(bytes: number): string {
  return bytes < 1024 * 1024
    ? `${Math.max(1, Math.round(bytes / 1024))} KB`
    : `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}
