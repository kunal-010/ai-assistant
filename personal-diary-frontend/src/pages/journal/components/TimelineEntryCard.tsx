import { motion } from "framer-motion";
import { cn } from "@/lib/utils";
import type { JournalEntry } from "../../../shared/hooks/api/journal";
import { CATEGORY_COLORS, CATEGORY_LABELS } from "./journalEntryPresentation";
import { SimilarThoughtsTrigger } from "./SimilarThoughtsTrigger";

interface TimelineEntryCardProps {
	entry: JournalEntry;
	index: number;
}

export function TimelineEntryCard({ entry, index }: TimelineEntryCardProps) {
	const categoryStyles =
		CATEGORY_COLORS[entry.category] ?? "bg-muted-foreground text-muted-foreground";
	const [dotColor, labelColor] = categoryStyles.split(" ");

	return (
		<motion.div
			initial={{ opacity: 0, y: 20 }}
			animate={{ opacity: 1, y: 0 }}
			transition={{
				duration: 0.5,
				delay: index * 0.08,
				ease: "easeOut",
			}}
			className="relative flex gap-4 sm:gap-6 group"
		>
			<div className="relative z-10 flex-shrink-0 mt-1">
				<div
					className={cn(
						"w-6 h-6 sm:w-8 sm:h-8 rounded-full flex items-center justify-center ring-4 ring-background transition-transform duration-300 group-hover:scale-110",
						dotColor,
					)}
				>
					<div className="w-2 h-2 rounded-full bg-background/90" />
				</div>
			</div>

			<div className="flex-1 min-w-0">
				<div className="flex items-baseline gap-3 mb-1">
					<span className="text-sm font-medium text-foreground/90">{entry.date}</span>
					<span
						className={cn("text-xs font-medium uppercase tracking-wider opacity-70", labelColor)}
					>
						{CATEGORY_LABELS[entry.category] ?? entry.category}
					</span>
				</div>

				<div className="p-4 rounded-lg transition-colors duration-300 bg-card hover:bg-muted/30 border border-transparent hover:border-border/50">
					<p className="text-sm leading-relaxed text-muted-foreground transition-colors duration-300 group-hover:text-foreground">
						{entry.preview}
					</p>

					<div className="mt-4 flex items-center justify-end">
						<SimilarThoughtsTrigger entry={entry} />
					</div>
				</div>
			</div>
		</motion.div>
	);
}
