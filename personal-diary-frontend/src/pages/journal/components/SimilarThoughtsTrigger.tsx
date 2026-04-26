import { SparklesIcon } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import type { JournalEntry } from "../../../shared/hooks/api/journal";
import { SimilarThoughtsDialog } from "./SimilarThoughtsDialog";

interface SimilarThoughtsTriggerProps {
  entry: JournalEntry;
}

export function SimilarThoughtsTrigger({ entry }: SimilarThoughtsTriggerProps) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      <Button
        type="button"
        variant="ghost"
        size="sm"
        onClick={() => setIsOpen(true)}
        className="h-auto rounded-full px-3 py-1.5 text-xs font-medium text-muted-foreground hover:bg-primary/8 hover:text-primary cursor-pointer"
      >
        <SparklesIcon className="size-3.5" />
        Find similar thoughts
        <span className="rounded-full bg-primary/10 px-1.5 py-0.5 text-[10px] font-semibold tracking-[0.18em] text-primary uppercase">
          AI
        </span>
      </Button>

      <SimilarThoughtsDialog
        entry={entry}
        isOpen={isOpen}
        onOpenChange={setIsOpen}
      />
    </>
  );
}
