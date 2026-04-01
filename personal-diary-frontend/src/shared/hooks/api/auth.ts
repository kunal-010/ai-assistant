import {
	type UseMutationOptions,
	type UseMutationResult,
	useMutation,
} from "@tanstack/react-query";
import {
	type LoginRequest,
	type LogoutResponse,
	loginApi,
	logoutApi,
	type RefreshTokenRequest,
	refreshTokenApi,
	type TokenPairResponse,
} from "../../api/auth";
import type { ApiClientError } from "../../api/client";

export const useLoginMutation = (
	options?: Omit<UseMutationOptions<TokenPairResponse, ApiClientError, LoginRequest>, "mutationFn">,
): UseMutationResult<TokenPairResponse, ApiClientError, LoginRequest> => {
	return useMutation({
		mutationFn: loginApi,
		...options,
	});
};

export const useRefreshTokenMutation = (
	options?: Omit<
		UseMutationOptions<TokenPairResponse, ApiClientError, RefreshTokenRequest>,
		"mutationFn"
	>,
): UseMutationResult<TokenPairResponse, ApiClientError, RefreshTokenRequest> => {
	return useMutation({
		mutationFn: refreshTokenApi,
		...options,
	});
};

export const useLogoutMutation = (
	options?: Omit<UseMutationOptions<LogoutResponse, ApiClientError, void>, "mutationFn">,
): UseMutationResult<LogoutResponse, ApiClientError, void> => {
	return useMutation({
		mutationFn: logoutApi,
		...options,
	});
};
