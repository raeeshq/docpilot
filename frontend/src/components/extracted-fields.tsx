import { Badge } from "@/components/ui/badge"
import {
  FIELD_LABELS,
  formatAmount,
  formatDate,
  formatLabel,
} from "@/lib/format"
import type { ProcessedDocument } from "@/lib/types"

function fieldRows(document: ProcessedDocument) {
  if (document.document_type === "invoice") {
    const invoice = document.extraction
    return [
      { key: "vendor_name", value: invoice.vendor_name },
      { key: "invoice_number", value: invoice.invoice_number },
      {
        key: "invoice_date",
        value: invoice.invoice_date && formatDate(invoice.invoice_date),
      },
      {
        key: "due_date",
        value: invoice.due_date && formatDate(invoice.due_date),
      },
      {
        key: "total_amount",
        value:
          invoice.total_amount &&
          formatAmount(invoice.total_amount, invoice.currency),
      },
      { key: "currency", value: invoice.currency },
    ]
  }

  const receipt = document.extraction
  return [
    { key: "merchant_name", value: receipt.merchant_name },
    {
      key: "receipt_date",
      value: receipt.receipt_date && formatDate(receipt.receipt_date),
    },
    {
      key: "total_amount",
      value:
        receipt.total_amount &&
        formatAmount(receipt.total_amount, receipt.currency),
    },
    { key: "currency", value: receipt.currency },
    {
      key: "category",
      value: receipt.category && formatLabel(receipt.category),
    },
  ]
}

export function ExtractedFields({ document }: { document: ProcessedDocument }) {
  const unreadable = new Set<string>(document.extraction.unreadable_fields)

  return (
    <section>
      <h3 className="text-base font-semibold">Extracted fields</h3>
      <p className="mt-1 text-sm text-muted-foreground">
        The values read from the {document.document_type}.
      </p>
      <dl className="mt-4 grid gap-2 sm:grid-cols-2">
        {fieldRows(document).map(({ key, value }) => (
          <div key={key} className="rounded-lg border bg-muted/30 p-3">
            <dt className="text-xs font-medium text-muted-foreground">
              {FIELD_LABELS[key]}
            </dt>
            <dd className="mt-1 text-sm font-medium break-words">
              {value ?? (
                <span className="font-normal text-muted-foreground">
                  Not found
                </span>
              )}
            </dd>
            {unreadable.has(key) && (
              <Badge variant="warning" className="mt-2">
                Unreadable
              </Badge>
            )}
          </div>
        ))}
      </dl>
    </section>
  )
}
