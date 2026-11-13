import { cn } from "@/lib/utils"

interface DocumentPreviewProps {
  file: File
  url: string
  className?: string
}

export function DocumentPreview({
  file,
  url,
  className,
}: DocumentPreviewProps) {
  const title = `Preview of ${file.name}`

  return (
    <div
      className={cn(
        "h-[520px] overflow-hidden rounded-xl border bg-muted lg:h-[720px]",
        className
      )}
    >
      {file.type.startsWith("image/") ? (
        <img src={url} alt={title} className="size-full object-contain p-4" />
      ) : (
        <iframe
          src={`${url}#navpanes=0&view=FitH`}
          title={title}
          className="size-full bg-card"
        />
      )}
    </div>
  )
}
