import { useInfiniteQuery, useMutation } from "@tanstack/react-query";
import { type JournalCategory, listJournalEntriesApi, type JournalEntryResponse, upsertJournalEntryApi } from "../../api/journal";
import { JOURNAL_ENTRIES_QUERY_KEY } from "../../constants/query-keys";

export const WRITING_CATEGORIES = ["daily log", "finance", "ideas", "work", "other"] as const;

export const TABS = ["All", ...WRITING_CATEGORIES] as const;

export type Category = (typeof WRITING_CATEGORIES)[number];
export type Tab = (typeof TABS)[number];

export interface JournalEntry {
	id: string;
	date: string;
	preview: string;
	category: Category;
}

export interface UseJournalEntriesOptions {
	activeTab?: Tab;
	startDate?: string;
	endDate?: string;
	maxPageSize?: number;
}

export function useJournalEntries(options: UseJournalEntriesOptions) {
	const category = options.activeTab === "All" || !options.activeTab ? undefined : (options.activeTab as JournalCategory);

	const query = useInfiniteQuery({
		queryKey: [JOURNAL_ENTRIES_QUERY_KEY, options.activeTab, options.startDate, options.endDate, options.maxPageSize],
		queryFn: ({ pageParam }) =>
			listJournalEntriesApi({ 
				category, 
				cursor: pageParam as string | undefined, 
				startDate: options.startDate, 
				endDate: options.endDate, 
				maxPageSize: options.maxPageSize 
			}),
		initialPageParam: undefined as string | undefined,
		getNextPageParam: (lastPage) => lastPage.next_cursor || undefined,
	});

	const entries: JournalEntry[] =
		query.data?.pages.flatMap((page) =>
			page.items.map((item) => {
				const dateObj = new Date(item.created_at);
				return {
					id: item.id,
					date: new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric" }).format(
						dateObj,
					),
					preview: item.content,
					category: item.category as Category,
				};
			}),
		) ?? [];

	return {
		entries,
		isLoading: query.isLoading,
		isError: query.isError,
		error: query.error,
		fetchNextPage: query.fetchNextPage,
		hasNextPage: query.hasNextPage,
		isFetchingNextPage: query.isFetchingNextPage,
	};
}

export const useUpsertJournalEntry = () => {
	return useMutation<JournalEntryResponse, Error, Parameters<typeof upsertJournalEntryApi>[0]>({
		mutationFn: upsertJournalEntryApi,
	});
};
