import { BrainCircuitIcon, RefreshCcwIcon, SparklesIcon, XIcon } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
	Dialog,
	DialogClose,
	DialogContent,
	DialogDescription,
	DialogFooter,
	DialogHeader,
	DialogTitle,
} from "@/components/ui/dialog";
import { Spinner } from "@/components/ui/spinner";
import type { JournalEntry } from "../../../shared/hooks/api/journal";
import { useSimilarJournalEntries } from "../../../shared/hooks/api/journal";
import { CATEGORY_LABELS } from "./journalEntryPresentation";
import { SimilarThoughtItem } from "./SimilarThoughtItem";

interface SimilarThoughtsDialogProps {
	entry: JournalEntry;
	isOpen: boolean;
	onOpenChange: (isOpen: boolean) => void;
}

export function SimilarThoughtsDialog({ entry, isOpen, onOpenChange }: SimilarThoughtsDialogProps) {
	const {
		entries: similarEntries,
		isFetching,
		isError,
		refetch,
	} = useSimilarJournalEntries({
		entryId: entry.id,
		enabled: isOpen,
		maxPageSize: 10,
	});
	const visibleEntries = similarEntries.slice(0, 10);
	const categoryLabel = CATEGORY_LABELS[entry.category] ?? entry.category;

	return (
		<Dialog open={isOpen} onOpenChange={onOpenChange}>
			<DialogContent
				className="w-[calc(100%-1rem)] max-h-[calc(100dvh-0.75rem)] max-w-3xl overflow-hidden p-0"
				showCloseButton={false}
			>
				<div className="relative flex max-h-[calc(100dvh-0.75rem)] flex-col overflow-hidden">
					<div className="absolute inset-x-0 top-0 h-32 bg-gradient-to-br from-primary/12 via-accent/10 to-transparent" />

					<div className="relative border-b border-border/50 px-5 pt-5 pb-4 sm:px-7 sm:pt-7 sm:pb-5">
						<div className="flex items-start justify-between gap-4">
							<DialogHeader className="space-y-3">
								<div className="flex flex-wrap items-center gap-2">
									<span className="inline-flex items-center gap-2 rounded-full border border-primary/20 bg-primary/8 px-3 py-1 text-xs font-semibold tracking-[0.22em] text-primary uppercase">
										<SparklesIcon className="size-3.5" />
										Related Thoughts
									</span>
								</div>
								<DialogTitle className="text-xl sm:text-2xl">Find similar thoughts</DialogTitle>
								<DialogDescription className="max-w-2xl">
									Here are a few past entries that feel close to what you wrote.
								</DialogDescription>
							</DialogHeader>

							<DialogClose asChild>
								<Button
									type="button"
									variant="ghost"
									size="icon-sm"
									className="mt-0.5 shrink-0 rounded-full text-muted-foreground hover:bg-muted hover:text-foreground cursor-pointer"
									aria-label="Close"
								>
									<XIcon className="size-4" />
								</Button>
							</DialogClose>
						</div>
					</div>

					<div className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-5 py-4 sm:px-7 sm:py-6">
						<div className="space-y-5 sm:space-y-6">
							<section className="rounded-2xl border border-border/60 bg-muted/30 px-4 py-4 sm:px-5 sm:py-5">
								<div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-[0.18em] text-muted-foreground">
									<BrainCircuitIcon className="size-3.5" />
									Starting from this thought
								</div>
								<div className="mt-3 flex flex-wrap items-center gap-3">
									<span className="text-sm font-medium text-foreground/90">{entry.date}</span>
									<span className="rounded-full border border-border/70 bg-background/80 px-2.5 py-1 text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
										{categoryLabel}
									</span>
								</div>
								<p className="mt-3 text-sm leading-6 text-foreground/80">{entry.preview}</p>
							</section>

							<section className="space-y-4">
								<div className="flex items-center justify-between gap-3">
									<div className="space-y-1">
										<h3 className="text-sm font-semibold text-foreground">Similar thoughts</h3>
										<p className="text-sm text-muted-foreground">
											{visibleEntries.length > 0
												? `${visibleEntries.length} similar thought${
														visibleEntries.length === 1 ? "" : "s"
													} found`
												: "Matching thoughts will show up here."}
										</p>
									</div>
								</div>

								{isFetching ? (
									<div className="flex min-h-56 flex-col items-center justify-center gap-3 rounded-2xl border border-dashed border-border/70 bg-muted/20 px-6 text-center">
										<Spinner className="size-6 text-primary" />
										<div className="space-y-1">
											<p className="text-sm font-medium text-foreground">
												Looking through your past thoughts
											</p>
											<p className="text-sm text-muted-foreground">
												Finding entries that feel similar to this one.
											</p>
										</div>
									</div>
								) : isError ? (
									<div className="flex min-h-56 flex-col items-center justify-center gap-4 rounded-2xl border border-destructive/20 bg-destructive/5 px-6 text-center">
										<div className="space-y-1">
											<p className="text-sm font-medium text-foreground">
												We couldn&apos;t load similar thoughts
											</p>
											<p className="text-sm text-muted-foreground">Please try again in a moment.</p>
										</div>
										<Button type="button" variant="outline" onClick={() => refetch()}>
											<RefreshCcwIcon className="size-4" />
											Try Again
										</Button>
									</div>
								) : visibleEntries.length === 0 ? (
									<div className="flex min-h-56 flex-col items-center justify-center gap-3 rounded-2xl border border-dashed border-border/70 bg-muted/20 px-6 text-center">
										<p className="text-sm font-medium text-foreground">No similar thoughts yet</p>
										<p className="max-w-md text-sm text-muted-foreground">
											Keep writing and we&apos;ll have more to connect with this thought later.
										</p>
									</div>
								) : (
									<div className="space-y-3">
										{visibleEntries.map((similarEntry, index) => (
											<SimilarThoughtItem
												key={similarEntry.id}
												entry={similarEntry}
												index={index}
											/>
										))}
									</div>
								)}
							</section>
						</div>
					</div>

					<div className="border-t border-border/50 bg-card/95 px-5 pt-4 pb-12 backdrop-blur sm:px-7">
						<DialogFooter>
							<DialogClose asChild>
								<Button type="button" variant="outline">
									Close
								</Button>
							</DialogClose>
						</DialogFooter>
					</div>
				</div>
			</DialogContent>
		</Dialog>
	);
}
