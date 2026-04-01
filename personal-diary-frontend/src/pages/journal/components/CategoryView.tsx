import { motion } from "framer-motion";
import type { Tab } from "../../../shared/hooks/api/journal";
import { formatFullDate } from "../../../shared/utils/date";
import { EntryInput } from "./EntryInput";
import { PastEntriesList } from "./PastEntriesList";

interface CategoryViewProps {
  activeTab: Tab;
}

export function CategoryView({ activeTab }: CategoryViewProps) {
  return (
    <motion.div
      key={activeTab}
      initial={{ opacity: 0, x: 20, rotateY: -5 }}
      animate={{ opacity: 1, x: 0, rotateY: 0 }}
      exit={{ opacity: 0, x: -20, rotateY: 5 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className="flex-1 flex flex-col origin-left"
    >
      {/* Date Header */}
      <div className="text-center mb-6 sm:mb-8">
        <h2 className="text-2xl sm:text-3xl font-medium text-foreground">
          {formatFullDate(new Date())}
        </h2>
        <p className="text-muted-foreground mt-2 italic text-sm capitalize">
          Writing in {activeTab}
        </p>
      </div>

      <EntryInput category={activeTab} />

      <PastEntriesList activeTab={activeTab} />
    </motion.div>
  );
}
