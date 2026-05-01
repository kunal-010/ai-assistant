import axios, {
	type AxiosError,
	type AxiosInstance,
	type InternalAxiosRequestConfig,
} from "axios";

const DEFAULT_API_BASE_URL = "http://127.0.0.1:8000";
const ACCESS_TOKEN_KEY = "pd_access_token";
const REFRESH_TOKEN_KEY = "pd_refresh_token";

export const getAccessToken = (): string | null => {
	return localStorage.getItem(ACCESS_TOKEN_KEY);
};

export const setAccessToken = (token: string): void => {
	localStorage.setItem(ACCESS_TOKEN_KEY, token);
};

export const clearAccessToken = (): void => {
	localStorage.removeItem(ACCESS_TOKEN_KEY);
};

export const getRefreshToken = (): string | null => {
	return localStorage.getItem(REFRESH_TOKEN_KEY);
};

export const setRefreshToken = (token: string): void => {
	localStorage.setItem(REFRESH_TOKEN_KEY, token);
};

export const clearRefreshToken = (): void => {
	localStorage.removeItem(REFRESH_TOKEN_KEY);
};

export const clearTokens = (): void => {
	clearAccessToken();
	clearRefreshToken();
};

export type CreateApiClientOptions = {
	baseURL?: string;
	getToken?: () => string | null;
	onUnauthorized?: (error: AxiosError) => void;
};

export type ApiErrorResponse = {
	status?: string;
	message?: string;
	error_code?: string;
	details?: unknown;
};

type RetriableRequestConfig = InternalAxiosRequestConfig & {
	_retry?: boolean;
};

type RefreshTokenResponse = {
	access_token: string;
	refresh_token: string;
};

export class ApiClientError extends Error {
	public readonly status: number | null;
	public readonly code: string | null;
	public readonly details: unknown;

	constructor({
		message,
		status,
		code,
		details,
	}: {
		message: string;
		status: number | null;
		code: string | null;
		details?: unknown;
	}) {
		super(message);
		this.name = "ApiClientError";
		this.status = status;
		this.code = code;
		this.details = details;
	}
}

export const toApiClientError = (error: unknown): ApiClientError => {
	if (axios.isAxiosError<ApiErrorResponse>(error)) {
		const message = error.response?.data?.message ?? error.message ?? "Unexpected API error";
		const status = error.response?.status ?? null;
		const code = error.response?.data?.error_code ?? null;
		const details = error.response?.data?.details;
		return new ApiClientError({ message, status, code, details });
	}

	if (error instanceof Error) {
		return new ApiClientError({
			message: error.message,
			status: null,
			code: null,
		});
	}

	return new ApiClientError({
		message: "Unexpected API error",
		status: null,
		code: null,
		details: error,
	});
};

const isRefreshRequest = (config: Pick<InternalAxiosRequestConfig, "url">): boolean => {
	return config.url?.includes("/auth/refresh") ?? false;
};

export const createApiClient = ({
	baseURL = import.meta.env.VITE_API_URL ?? DEFAULT_API_BASE_URL,
	getToken = getAccessToken,
	onUnauthorized,
}: CreateApiClientOptions = {}): AxiosInstance => {
	const client = axios.create({
		baseURL,
		timeout: 10_000,
		headers: {
			"Content-Type": "application/json",
		},
	});

	const refreshClient = axios.create({
		baseURL,
		timeout: 10_000,
		headers: {
			"Content-Type": "application/json",
		},
	});

	let refreshPromise: Promise<string> | null = null;

	const refreshAccessToken = async (): Promise<string> => {
		if (refreshPromise) {
			return refreshPromise;
		}

		const refreshToken = getRefreshToken();
		if (!refreshToken) {
			throw new Error("Missing refresh token");
		}

		refreshPromise = refreshClient
			.post<RefreshTokenResponse>("/auth/refresh", {
				refresh_token: refreshToken,
			})
			.then((response) => {
				const { access_token, refresh_token } = response.data;
				setAccessToken(access_token);
				setRefreshToken(refresh_token);
				return access_token;
			})
			.catch((error: unknown) => {
				clearTokens();
				throw error;
			})
			.finally(() => {
				refreshPromise = null;
			});

		return refreshPromise;
	};

	client.interceptors.request.use((config) => {
		const token = getToken();
		if (token) {
			config.headers.Authorization = `Bearer ${token}`;
		}
		return config;
	});

	client.interceptors.response.use(
		(response) => response,
		async (error: AxiosError) => {
			const originalRequest = error.config as RetriableRequestConfig | undefined;

			if (
				error.response?.status === 401 &&
				originalRequest &&
				!originalRequest._retry &&
				!isRefreshRequest(originalRequest)
			) {
				if (!getRefreshToken()) {
					clearTokens();
					if (onUnauthorized) onUnauthorized(error);
					return Promise.reject(error);
				}

				originalRequest._retry = true;

				try {
					const accessToken = await refreshAccessToken();
					originalRequest.headers.Authorization = `Bearer ${accessToken}`;
					return client(originalRequest);
				} catch (refreshError) {
					clearTokens();
					if (onUnauthorized) onUnauthorized(error);
					return Promise.reject(refreshError);
				}
			}

			if (error.response?.status === 401 && onUnauthorized) {
				onUnauthorized(error);
			}

			return Promise.reject(error);
		},
	);

	return client;
};

export const apiClient = createApiClient();
