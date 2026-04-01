import { lazy, Suspense } from "react";
import { createBrowserRouter } from "react-router-dom";
import { Spinner } from "@/components/ui/spinner";
import { RequireAuth, RequireGuest } from "./AuthGuard";

// Lazy load pages
const HomePage = lazy(() => import("../../pages/HomePage"));
const LoginPage = lazy(() => import("../../pages/auth/LoginPage"));
const SignupPage = lazy(() => import("../../pages/auth/SignupPage"));
const LandingPage = lazy(() => import("../../pages/journal/LandingPage"));

const Loading = () => (
	<div className="flex items-center justify-center min-h-screen">
		<Spinner className="size-12 text-primary" />
	</div>
);

export const router = createBrowserRouter([
	{
		path: "/",
		element: (
			<Suspense fallback={<Loading />}>
				<HomePage />
			</Suspense>
		),
	},
	{
		element: <RequireGuest />,
		children: [
			{
				path: "login",
				element: (
					<Suspense fallback={<Loading />}>
						<LoginPage />
					</Suspense>
				),
			},
			{
				path: "signup",
				element: (
					<Suspense fallback={<Loading />}>
						<SignupPage />
					</Suspense>
				),
			},
		],
	},
	{
		element: <RequireAuth />,
		children: [
			{
				path: "journal",
				element: (
					<Suspense fallback={<Loading />}>
						<LandingPage />
					</Suspense>
				),
			},
		],
	},
]);
