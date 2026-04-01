import { apiClient, toApiClientError } from "./client";

export type LoginRequest = {
	email: string;
	password: string;
};

export type TokenPairResponse = {
	access_token: string;
	refresh_token: string;
	token_type: string;
	expires_in: number;
};

export type RefreshTokenRequest = {
	refresh_token: string;
};

export type LogoutResponse = {
	status: string;
	message: string;
};

export const loginApi = async ({ email, password }: LoginRequest): Promise<TokenPairResponse> => {
	try {
		const formData = new URLSearchParams();
		formData.set("username", email);
		formData.set("password", password);

		const response = await apiClient.post<TokenPairResponse>("/auth/login", formData, {
			headers: {
				"Content-Type": "application/x-www-form-urlencoded",
			},
		});

		return response.data;
	} catch (error) {
		throw toApiClientError(error);
	}
};

export const refreshTokenApi = async (payload: RefreshTokenRequest): Promise<TokenPairResponse> => {
	try {
		const response = await apiClient.post<TokenPairResponse>("/auth/refresh", payload);
		return response.data;
	} catch (error) {
		throw toApiClientError(error);
	}
};

export const logoutApi = async (): Promise<LogoutResponse> => {
	try {
		const response = await apiClient.post<LogoutResponse>("/auth/logout");
		return response.data;
	} catch (error) {
		throw toApiClientError(error);
	}
};
