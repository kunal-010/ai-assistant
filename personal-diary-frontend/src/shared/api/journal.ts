import { apiClient, toApiClientError } from "./client";

export type JournalCategory = "daily log" | "finance" | "ideas" | "work" | "other";

export interface JournalEntryResponse {
	id: string;
	user_id: string;
	content: string;
	category: JournalCategory;
	created_at: string;
	updated_at: string;
}

export interface JournalEntryListResponse {
	items: JournalEntryResponse[];
	next_cursor: string | null;
}

export interface JournalEntryCreate {
	id?: string;
	category: JournalCategory;
	content: string;
}

export interface ListJournalEntriesRequest {
	maxPageSize?: number;
	cursor?: string;
	category?: JournalCategory;
	startDate?: string;
	endDate?: string;
}

export const listJournalEntriesApi = async (
	params: ListJournalEntriesRequest,
): Promise<JournalEntryListResponse> => {
	try {
		const response = await apiClient.get<JournalEntryListResponse>("/journal-entry/", {
			params,
		});
		return response.data;
	} catch (error) {
		throw toApiClientError(error);
	}
};

export const upsertJournalEntryApi = async (
	entry: JournalEntryCreate,
): Promise<JournalEntryResponse> => {
	try {
		const response = await apiClient.post<JournalEntryResponse>("/journal-entry/", entry);
		return response.data;
	} catch (error) {
		throw toApiClientError(error);
	}
};

export interface SearchJournalEntriesRequest {
	query: string;
}

export const searchJournalEntriesApi = async (
	params: SearchJournalEntriesRequest,
): Promise<JournalEntryListResponse> => {
	try {
		const response = await apiClient.get<JournalEntryListResponse>("/journal-entry/search", {
			params,
		});
		return response.data;
	} catch (error) {
		throw toApiClientError(error);
	}
};

export interface SimilarJournalEntriesRequest {
	entryId: string;
	maxPageSize?: number;
}

export const getSimilarJournalEntriesApi = async ({
	entryId,
	maxPageSize = 10,
}: SimilarJournalEntriesRequest): Promise<JournalEntryListResponse> => {
	try {
		const response = await apiClient.get<JournalEntryListResponse>(
			`/journal-entry/${entryId}/similar`,
			{
				params: { maxPageSize },
			},
		);
		return response.data;
	} catch (error) {
		throw toApiClientError(error);
	}
};
