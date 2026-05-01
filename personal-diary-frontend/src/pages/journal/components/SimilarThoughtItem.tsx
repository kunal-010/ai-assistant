import { motion } from "framer-motion";

import { cn } from "@/lib/utils";
import type { JournalEntry } from "../../../shared/hooks/api/journal";
import { CATEGORY_COLORS, CATEGORY_LABELS } from "./journalEntryPresentation";

interface SimilarThoughtItemProps {
	entry: JournalEntry;
	index: number;
}

export function SimilarThoughtItem({ entry, index }: SimilarThoughtItemProps) {
	const categoryStyles =
		CATEGORY_COLORS[entry.category] ?? "bg-muted-foreground text-muted-foreground";
	const [dotColor, labelColor] = categoryStyles.split(" ");

	return (
		<motion.article
			initial={{ opacity: 0, y: 12 }}
			animate={{ opacity: 1, y: 0 }}
			transition={{ duration: 0.3, delay: index * 0.04, ease: "easeOut" }}
			className="rounded-2xl border border-border/60 bg-background/80 p-4 shadow-sm transition-colors hover:border-border hover:bg-background"
		>
			<div className="flex flex-wrap items-center gap-3">
				<div className="flex items-center gap-2 text-sm font-medium text-foreground/90">
					<span className={cn("size-2.5 rounded-full", dotColor)} />
					<span>{entry.date}</span>
				</div>
				<span
					className={cn(
						"rounded-full border px-2.5 py-1 text-[11px] font-semibold uppercase tracking-[0.18em]",
						labelColor,
					)}
				>
					{CATEGORY_LABELS[entry.category] ?? entry.category}
				</span>
			</div>

			<p className="mt-3 text-sm leading-6 text-muted-foreground">{entry.preview}</p>
		</motion.article>
	);
}
