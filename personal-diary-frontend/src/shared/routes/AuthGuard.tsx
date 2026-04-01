import { Navigate, Outlet, useLocation } from "react-router-dom";
import { getAccessToken } from "@/shared/api/client";

export const RequireAuth = () => {
	const isAuthenticated = !!getAccessToken();
	const location = useLocation();

	if (!isAuthenticated) {
		return <Navigate to="/login" state={{ from: location }} replace />;
	}

	return <Outlet />;
};

export const RequireGuest = () => {
	const isAuthenticated = !!getAccessToken();
	const location = useLocation();

	if (isAuthenticated) {
		return <Navigate to="/journal" state={{ from: location }} replace />;
	}

	return <Outlet />;
};
