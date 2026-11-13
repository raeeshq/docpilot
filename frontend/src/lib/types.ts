// Mirrors the response of POST /documents (backend/app/api/schemas.py).
// Decimals arrive as strings and dates as YYYY-MM-DD.

type ExpenseCategory =
  | "travel"
  | "lodging"
  | "meals"
  | "office_supplies"
  | "training"
  | "other"

type InvoiceField =
  | "vendor_name"
  | "invoice_number"
  | "invoice_date"
  | "due_date"
  | "total_amount"
  | "currency"

type ReceiptField =
  "merchant_name" | "receipt_date" | "total_amount" | "currency" | "category"

interface ExtractedInvoice {
  vendor_name: string | null
  invoice_number: string | null
  invoice_date: string | null
  due_date: string | null
  total_amount: string | null
  currency: string | null
  unreadable_fields: InvoiceField[]
}

interface ExtractedReceipt {
  merchant_name: string | null
  receipt_date: string | null
  total_amount: string | null
  currency: string | null
  category: ExpenseCategory | null
  unreadable_fields: ReceiptField[]
}

interface Issue {
  type: string
  field: string
  message: string
}

interface ValidationResult {
  decision: "approved" | "needs_review"
  issues: Issue[]
}

export type DocumentResponse =
  | {
      document_type: "invoice"
      extraction: ExtractedInvoice
      validation: ValidationResult
      message: null
    }
  | {
      document_type: "receipt"
      extraction: ExtractedReceipt
      validation: ValidationResult
      message: null
    }
  | {
      document_type: "other" | "unreadable"
      extraction: null
      validation: null
      message: string
    }

export type ProcessedDocument = Extract<
  DocumentResponse,
  { document_type: "invoice" | "receipt" }
>
