import axios, { type AxiosError, type AxiosInstance } from "axios";
import { refreshTokenApi } from "./auth";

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

	let isRefreshing = false;
	let failedQueue: {
		resolve: (token: string) => void;
		reject: (error: any) => void;
	}[] = [];

	const processQueue = (error: any, token: string | null = null) => {
		failedQueue.forEach((prom) => {
			if (error) {
				prom.reject(error);
			} else if (token) {
				prom.resolve(token);
			}
		});
		failedQueue = [];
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
			const originalRequest = error.config as any;

			if (error.response?.status === 401 && originalRequest && !originalRequest._retry) {
				if (isRefreshing) {
					return new Promise((resolve, reject) => {
						failedQueue.push({ resolve, reject });
					})
						.then((token) => {
							originalRequest.headers.Authorization = `Bearer ${token}`;
							return client(originalRequest);
						})
						.catch((err) => Promise.reject(err));
				}

				const refreshToken = getRefreshToken();
				if (!refreshToken) {
					clearTokens();
					if (onUnauthorized) onUnauthorized(error);
					return Promise.reject(error);
				}

				originalRequest._retry = true;
				isRefreshing = true;

				try {
					const response = await refreshTokenApi({ refresh_token: refreshToken });

					const { access_token, refresh_token } = response;
					setAccessToken(access_token);
					setRefreshToken(refresh_token);

					processQueue(null, access_token);
					originalRequest.headers.Authorization = `Bearer ${access_token}`;
					return client(originalRequest);
				} catch (refreshError) {
					processQueue(refreshError, null);
					clearTokens();
					if (onUnauthorized) onUnauthorized(error);
					return Promise.reject(refreshError);
				} finally {
					isRefreshing = false;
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
