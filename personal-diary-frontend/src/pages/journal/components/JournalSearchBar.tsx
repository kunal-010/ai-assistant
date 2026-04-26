import { SearchIcon, SparklesIcon, XIcon } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useState, useCallback } from "react";
import { useDebouncedCallback } from "use-debounce";
import { Input } from "../../../components/ui/input";

interface JournalSearchBarProps {
  onQueryChange: (query: string) => void;
  isFetching: boolean;
  resultCount: number;
  searchQuery: string;
}

export function JournalSearchBar({
  onQueryChange,
  isFetching,
  resultCount,
  searchQuery,
}: JournalSearchBarProps) {
  const [searchInput, setSearchInput] = useState("");
  const isSearching = searchQuery.length > 0;

  const updateDebouncedQuery = useDebouncedCallback((value: string) => {
    onQueryChange(value);
  }, 500);

  const handleClear = useCallback(() => {
    setSearchInput("");
    updateDebouncedQuery.cancel();
    onQueryChange("");
  }, [updateDebouncedQuery, onQueryChange]);

  return (
    <div className="relative mb-8 max-w-xl mx-auto">
      <div className="relative group">
        <SearchIcon className="absolute left-3.5 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground group-focus-within:text-foreground transition-colors pointer-events-none" />
        <Input
          id="journal-search"
          value={searchInput}
          onChange={(e) => {
            setSearchInput(e.target.value);
            updateDebouncedQuery(e.target.value);
          }}
          placeholder="Search your thoughts..."
          className="pl-10 pr-10 h-11 bg-card/60 border-border/60 rounded-xl focus-visible:ring-1 focus-visible:ring-ring placeholder:italic placeholder:text-muted-foreground/60 transition-all"
        />
        <AnimatePresence>
          {searchInput && (
            <motion.button
              type="button"
              onClick={handleClear}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              transition={{ duration: 0.15 }}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground transition-colors"
              aria-label="Clear search"
            >
              <XIcon className="h-4 w-4" />
            </motion.button>
          )}
        </AnimatePresence>
      </div>

      {/* Search status badge */}
      <AnimatePresence>
        {isSearching && (
          <motion.div
            initial={{ opacity: 0, y: -4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -4 }}
            transition={{ duration: 0.2 }}
            className="absolute right-0 -bottom-6 flex items-center gap-1.5 text-xs text-muted-foreground"
          >
            {isFetching ? (
              <>
                <SparklesIcon className="h-3 w-3 animate-pulse" />
                <span>Searching semantically...</span>
              </>
            ) : (
              <>
                <SparklesIcon className="h-3 w-3" />
                <span>
                  {resultCount} result{resultCount !== 1 ? "s" : ""} for &quot;
                  {searchQuery}&quot;
                </span>
              </>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
