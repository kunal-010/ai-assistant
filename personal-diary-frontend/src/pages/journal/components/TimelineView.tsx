import { SparklesIcon } from "lucide-react";
import { motion } from "framer-motion";
import { useJournalEntries } from "../../../shared/hooks/api/journal";
import { TimelineEntryCard } from "./TimelineEntryCard";

export function TimelineView() {
  const { entries, isLoading, fetchNextPage, hasNextPage, isFetchingNextPage } =
    useJournalEntries({ activeTab: "All", maxPageSize: 20 });

  return (
    <motion.div
      key="timeline"
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 20 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className="flex-1"
    >
      <div className="text-center mb-6 sm:mb-8">
        <h2 className="text-2xl sm:text-3xl font-medium text-foreground">
          Your Thoughts
        </h2>
        <p className="text-muted-foreground mt-2 italic text-sm">
          A stream of consciousness across all categories
        </p>
      </div>

      <div className="relative pl-4 sm:pl-8 py-4 space-y-8">
        {!isLoading && entries.length > 0 && (
          <div className="absolute left-[27px] sm:left-[43px] top-6 bottom-6 w-px bg-border/50" />
        )}

        {isLoading ? (
          <div className="text-center py-12 text-muted-foreground italic animate-pulse">
            Loading thoughts...
          </div>
        ) : (
          <>
            {entries.map((entry, index) => (
              <TimelineEntryCard key={entry.id} entry={entry} index={index} />
            ))}

            {entries.length === 0 && (
              <div className="text-center py-12 text-muted-foreground italic">
                No entries found. Start writing in a category to see your
                timeline.
              </div>
            )}

            {hasNextPage && (
              <div className="pl-10 sm:pl-14">
                <button
                  type="button"
                  onClick={() => fetchNextPage()}
                  disabled={isFetchingNextPage}
                  className="inline-flex items-center gap-2 rounded-full border border-border/60 bg-card/70 px-4 py-2 text-sm text-muted-foreground transition-colors hover:bg-card hover:text-foreground disabled:opacity-50"
                >
                  {isFetchingNextPage ? (
                    <>
                      <SparklesIcon className="h-4 w-4 animate-pulse" />
                      Loading...
                    </>
                  ) : (
                    <>
                      <SparklesIcon className="h-4 w-4" />
                      Load More
                    </>
                  )}
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </motion.div>
  );
}
