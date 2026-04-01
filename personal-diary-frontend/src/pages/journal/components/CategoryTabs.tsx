import { motion } from "framer-motion";
import { cn } from "@/lib/utils";
import { TABS, type Tab } from "../../../shared/hooks/api/journal";

interface CategoryTabsProps {
  activeTab: Tab;
  onTabChange: (tab: Tab) => void;
}

export function CategoryTabs({ activeTab, onTabChange }: CategoryTabsProps) {
  return (
    <nav className="flex gap-2 mb-6 sm:mb-12 overflow-x-auto scrollbar-hide pb-1 -mx-4 px-4 sm:mx-0 sm:px-0 sm:flex-wrap sm:justify-center">
      {TABS.map((tab) => (
        <button
          key={tab}
          type="button"
          onClick={() => onTabChange(tab)}
          className={cn(
            "relative flex-shrink-0 px-4 sm:px-5 py-2 rounded-full text-sm transition-all duration-300",
            activeTab === tab
              ? "text-primary-foreground"
              : "text-muted-foreground cursor-pointer hover:text-foreground hover:bg-muted/50"
          )}
        >
          {activeTab === tab && (
            <motion.div
              layoutId="activeTab"
              className="absolute inset-0 bg-primary rounded-full"
              transition={{
                type: "spring",
                bounce: 0.2,
                duration: 0.6,
              }}
            />
          )}
          <span className="relative z-10 capitalize">{tab}</span>
        </button>
      ))}
    </nav>
  );
}
