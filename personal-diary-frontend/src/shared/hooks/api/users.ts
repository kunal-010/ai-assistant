import {
	type UseMutationOptions,
	type UseMutationResult,
	useMutation,
} from "@tanstack/react-query";
import type { ApiClientError } from "../../api/client";
import { createUserApi, type UserCreateRequest, type UserResponse } from "../../api/users";

export const useCreateUserMutation = (
	options?: Omit<UseMutationOptions<UserResponse, ApiClientError, UserCreateRequest>, "mutationFn">,
): UseMutationResult<UserResponse, ApiClientError, UserCreateRequest> => {
	return useMutation({
		mutationFn: createUserApi,
		...options,
	});
};
