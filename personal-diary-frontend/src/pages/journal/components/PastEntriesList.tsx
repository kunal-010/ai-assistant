import { type Tab, useJournalEntries } from "../../../shared/hooks/api/journal";
import { PastEntryItem } from "./PastEntryItem";
import { getYesterdayISO } from "../../../shared/utils/date";

interface PastEntriesListProps {
  activeTab: Tab;
}

export function PastEntriesList({ activeTab }: PastEntriesListProps) {
  const { entries, isLoading, hasNextPage, isFetchingNextPage, fetchNextPage } =
    useJournalEntries({
      activeTab,
      endDate: getYesterdayISO(),
      maxPageSize: 20,
    });
  return (
    <div className="mt-auto pt-8 sm:pt-12 border-t border-border/40">
      <h3 className="text-xs font-bold uppercase tracking-widest text-muted-foreground mb-5 sm:mb-6">
        Past Entries
      </h3>
      <div className="space-y-5 sm:space-y-6">
        {isLoading ? (
          <div className="text-sm text-muted-foreground/50 italic animate-pulse">
            Loading past entries...
          </div>
        ) : entries.length > 0 ? (
          <>
            {entries.map((entry) => (
              <PastEntryItem key={entry.id} entry={entry} />
            ))}
            {hasNextPage && (
              <button
                type="button"
                onClick={() => fetchNextPage()}
                disabled={isFetchingNextPage}
                className="w-full py-2 text-xs font-medium text-muted-foreground hover:text-foreground transition-colors disabled:opacity-50"
              >
                {isFetchingNextPage ? "Loading..." : "Load More"}
              </button>
            )}
          </>
        ) : (
          <p className="text-sm text-muted-foreground/50 italic">
            No past entries in this notebook yet.
          </p>
        )}
      </div>
    </div>
  );
}
