import type { JournalEntry } from "../../../shared/hooks/api/journal";

interface PastEntryItemProps {
  entry: JournalEntry;
}

export function PastEntryItem({ entry }: PastEntryItemProps) {
  return (
    <div className="group cursor-pointer">
      <div className="flex items-baseline justify-between mb-1">
        <span className="text-sm font-medium text-foreground/80 group-hover:text-primary transition-colors">
          {entry.date}
        </span>
      </div>
      <p className="text-muted-foreground text-sm line-clamp-1 group-hover:text-foreground/80 transition-colors">
        {entry.preview}
      </p>
    </div>
  );
}
