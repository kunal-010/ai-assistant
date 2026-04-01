import { apiClient, toApiClientError } from "./client";

export type UserCreateRequest = {
	name: string;
	email: string;
	password: string;
};

export type UserResponse = {
	id: string;
	name: string;
	email: string;
};

export const createUserApi = async (data: UserCreateRequest): Promise<UserResponse> => {
	try {
		const response = await apiClient.post<UserResponse>("/user/", data);
		return response.data;
	} catch (error) {
		throw toApiClientError(error);
	}
};
