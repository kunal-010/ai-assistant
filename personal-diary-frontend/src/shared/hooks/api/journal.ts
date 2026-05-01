import { useInfiniteQuery, useMutation, useQuery } from "@tanstack/react-query";
import {
	getSimilarJournalEntriesApi,
	type JournalCategory,
	type JournalEntryResponse,
	listJournalEntriesApi,
	searchJournalEntriesApi,
	upsertJournalEntryApi,
} from "../../api/journal";
import {
	JOURNAL_ENTRIES_QUERY_KEY,
	SEARCH_JOURNAL_ENTRIES_QUERY_KEY,
	SIMILAR_JOURNAL_ENTRIES_QUERY_KEY,
} from "../../constants/query-keys";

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

const formatJournalEntries = (items: JournalEntryResponse[]): JournalEntry[] =>
	items.map((item) => {
		const dateObj = new Date(item.created_at);
		return {
			id: item.id,
			date: new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric" }).format(dateObj),
			preview: item.content,
			category: item.category as Category,
		};
	});

export interface UseJournalEntriesOptions {
	activeTab?: Tab;
	startDate?: string;
	endDate?: string;
	maxPageSize?: number;
}

export function useJournalEntries(options: UseJournalEntriesOptions) {
	const category =
		options.activeTab === "All" || !options.activeTab
			? undefined
			: (options.activeTab as JournalCategory);

	const query = useInfiniteQuery({
		queryKey: [
			JOURNAL_ENTRIES_QUERY_KEY,
			options.activeTab,
			options.startDate,
			options.endDate,
			options.maxPageSize,
		],
		queryFn: ({ pageParam }) =>
			listJournalEntriesApi({
				category,
				cursor: pageParam as string | undefined,
				startDate: options.startDate,
				endDate: options.endDate,
				maxPageSize: options.maxPageSize,
			}),
		initialPageParam: undefined as string | undefined,
		getNextPageParam: (lastPage) => lastPage.next_cursor || undefined,
	});

	const entries: JournalEntry[] =
		query.data?.pages.flatMap((page) => formatJournalEntries(page.items)) ?? [];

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

export function useSearchJournalEntries(queryStr: string) {
	const query = useQuery({
		queryKey: [SEARCH_JOURNAL_ENTRIES_QUERY_KEY, queryStr],
		queryFn: () => searchJournalEntriesApi({ query: queryStr }),
		enabled: queryStr.length > 0,
	});

	const entries: JournalEntry[] = query.data?.items ? formatJournalEntries(query.data.items) : [];

	return {
		entries,
		isFetching: query.isFetching,
		isError: query.isError,
		error: query.error,
	};
}

export interface UseSimilarJournalEntriesOptions {
	entryId: string;
	enabled?: boolean;
	maxPageSize?: number;
}

export function useSimilarJournalEntries(options: UseSimilarJournalEntriesOptions) {
	const query = useQuery({
		queryKey: [SIMILAR_JOURNAL_ENTRIES_QUERY_KEY, options.entryId, options.maxPageSize],
		queryFn: () =>
			getSimilarJournalEntriesApi({
				entryId: options.entryId,
				maxPageSize: options.maxPageSize,
			}),
		enabled: (options.enabled ?? true) && options.entryId.length > 0,
	});

	const entries: JournalEntry[] = query.data?.items ? formatJournalEntries(query.data.items) : [];

	return {
		entries,
		isFetching: query.isFetching,
		isError: query.isError,
		error: query.error,
		refetch: query.refetch,
	};
}
