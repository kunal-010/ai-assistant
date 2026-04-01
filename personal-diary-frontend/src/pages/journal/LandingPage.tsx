import { AnimatePresence } from "framer-motion";
import { useSearchParams } from "react-router-dom";
import { CategoryTabs } from "./components/CategoryTabs";
import { CategoryView } from "./components/CategoryView";
import { LandingHeader } from "./components/LandingHeader";
import { TimelineView } from "./components/TimelineView";
import { TABS, type Tab } from "../../shared/hooks/api/journal";

export default function LandingPage() {
  const [searchParams, setSearchParams] = useSearchParams();

  // Derived activeTab from URL or default to 'All'
  const urlTab = searchParams.get("category");
  const activeTab: Tab = TABS.includes(urlTab as Tab) ? (urlTab as Tab) : "All";

  const handleTabChange = (tab: Tab) => {
    if (tab === "All") {
      searchParams.delete("category");
    } else {
      searchParams.set("category", tab);
    }
    setSearchParams(searchParams);
  };

  return (
    <div className="min-h-screen w-full bg-background text-foreground transition-colors duration-500 font-serif">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 py-6 sm:py-8 min-h-screen flex flex-col relative">
        <LandingHeader />

        <CategoryTabs activeTab={activeTab} onTabChange={handleTabChange} />

        <div className="flex-1 flex flex-col relative">
          <AnimatePresence mode="wait">
            {activeTab === "All" ? (
              <TimelineView />
            ) : (
              <CategoryView activeTab={activeTab} />
            )}
          </AnimatePresence>
        </div>
      </div>
    </div>
  );
}
