import { AlertCircle, Check, Loader2, PenLineIcon } from "lucide-react";
import { useEffect, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { useDebouncedCallback } from "use-debounce";
import { Textarea } from "@/components/ui/textarea";
import type { JournalCategory } from "../../../shared/api/journal";
import {
  useUpsertJournalEntry,
  type Tab,
  useJournalEntries,
} from "../../../shared/hooks/api/journal";
import { getTodayISO } from "../../../shared/utils/date";
import { JOURNAL_ENTRIES_QUERY_KEY } from "../../../shared/constants/query-keys";
import type { JournalEntryListResponse } from "../../../shared/api/journal";

interface EntryInputProps {
  category: string;
}

function updateEntryCache(
  oldData:
    | { pages: JournalEntryListResponse[]; pageParams: unknown[] }
    | undefined,
  savedEntry: JournalEntryListResponse["items"][number],
  pageSize?: number
) {
  if (!oldData) return oldData;

  const updatedPages = oldData.pages.map((page, pageIndex) => {
    if (pageIndex !== 0) return page;

    const existingIndex = page.items.findIndex(
      (item) => item.id === savedEntry.id
    );

    if (existingIndex === -1) {
      return {
        ...page,
        items:
          typeof pageSize === "number"
            ? [savedEntry, ...page.items].slice(0, pageSize)
            : [savedEntry, ...page.items],
      };
    }

    const updatedItems = [...page.items];
    updatedItems[existingIndex] = savedEntry;

    return {
      ...page,
      items: updatedItems,
    };
  });

  return { ...oldData, pages: updatedPages };
}

export function EntryInput({ category }: EntryInputProps) {
  const [entryText, setEntryText] = useState("");
  const [isInitialized, setIsInitialized] = useState(false);
  const queryClient = useQueryClient();
  const { mutate, isPending, isSuccess, isError, data } =
    useUpsertJournalEntry();

  const today = getTodayISO();
  const { entries, isLoading } = useJournalEntries({
    activeTab: category as Tab,
    startDate: today,
    endDate: today,
    maxPageSize: 1,
  });

  const existingEntry = entries?.length !== 0 ? entries[0] : null;

  useEffect(() => {
    if (!isLoading && !isInitialized) {
      setIsInitialized(true);
      if (existingEntry) {
        setEntryText(existingEntry.preview);
      }
    }
  }, [isLoading, existingEntry, isInitialized]);

  const saveEntry = (text: string) => {
    if (text.trim() === "") return;

    mutate(
      {
        id: data?.id ?? existingEntry?.id,
        category: category as JournalCategory,
        content: text,
      },
      {
        onSuccess: (savedEntry) => {
          queryClient.setQueryData(
            [JOURNAL_ENTRIES_QUERY_KEY, category as Tab, today, today, 1],
            (
              oldData:
                | { pages: JournalEntryListResponse[]; pageParams: unknown[] }
                | undefined
            ) => updateEntryCache(oldData, savedEntry, 1)
          );

          queryClient.setQueryData(
            [JOURNAL_ENTRIES_QUERY_KEY, "All", undefined, undefined, 20],
            (
              oldData:
                | { pages: JournalEntryListResponse[]; pageParams: unknown[] }
                | undefined
            ) => updateEntryCache(oldData, savedEntry)
          );
        },
      }
    );
  };

  const debouncedSave = useDebouncedCallback(saveEntry, 700);

  const handleTextChange = (text: string) => {
    setEntryText(text);
    debouncedSave(text);
  };

  return (
    <div className="relative mb-10 sm:mb-16 group">
      <Textarea
        value={entryText}
        onChange={(e) => handleTextChange(e.target.value)}
        placeholder="What's on your mind today?"
        className="w-full bg-transparent border-none resize-none text-base sm:text-lg leading-relaxed focus-visible:ring-0 shadow-none p-0 placeholder:text-muted-foreground/30 min-h-[180px] sm:min-h-[200px]"
        spellCheck={false}
      />
      <div className="absolute -left-6 top-1 opacity-0 group-focus-within:opacity-20 transition-opacity hidden sm:block">
        <PenLineIcon className="w-4 h-4" />
      </div>
      {entryText.trim() !== "" && (
        <div className="absolute bottom-2 right-2 flex items-center gap-1.5 text-xs text-muted-foreground/50 select-none animate-in fade-in duration-300">
          {isPending && (
            <>
              <Loader2 className="w-3 h-3 animate-spin" />
              <span>Saving...</span>
            </>
          )}
          {!isPending && isSuccess && data?.content === entryText && (
            <>
              <Check className="w-3 h-3" />
              <span>Saved</span>
            </>
          )}
          {!isPending && isError && (
            <>
              <AlertCircle className="w-3 h-3 text-destructive/80" />
              <span className="text-destructive/80">
                Not saved.{" "}
                <button
                  type="button"
                  onClick={() => saveEntry(entryText)}
                  className="underline hover:text-destructive transition-colors cursor-pointer"
                >
                  Retry
                </button>
              </span>
            </>
          )}
        </div>
      )}
    </div>
  );
}
