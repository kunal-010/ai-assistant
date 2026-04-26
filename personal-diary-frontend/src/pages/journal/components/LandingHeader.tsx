import { BookOpenIcon, LogOutIcon, MoonIcon, SunIcon } from "lucide-react";
import { useTheme } from "next-themes";
import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { LogoutDialog } from "@/pages/journal/components/LogoutDialog";
import { clearTokens } from "@/shared/api/client";

export function LandingHeader() {
	const [isLogoutDialogOpen, setIsLogoutDialogOpen] = useState(false);
	const { resolvedTheme, setTheme } = useTheme();
	const navigate = useNavigate();

	const toggleTheme = () => {
		setTheme(resolvedTheme === "dark" ? "light" : "dark");
	};

	const handleLogoutConfirm = () => {
		clearTokens();
		setIsLogoutDialogOpen(false);
		navigate("/login", { replace: true });
	};

	return (
		<>
			<header className="mb-6 flex items-center justify-between sm:mb-12">
				<div className="flex items-center gap-3 text-primary/80">
					<BookOpenIcon className="h-5 w-5 sm:h-6 sm:w-6" />
					<span className="text-xs font-medium tracking-widest uppercase opacity-70 sm:text-sm">
						Journal AI
					</span>
				</div>
				<div className="flex items-center gap-2">
					<Button
						variant="ghost"
						size="icon"
						onClick={toggleTheme}
						className="cursor-pointer rounded-full"
						aria-label={resolvedTheme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
					>
						{resolvedTheme === "dark" ? (
							<SunIcon className="h-5 w-5" />
						) : (
							<MoonIcon className="h-5 w-5" />
						)}
					</Button>
					<Button
						variant="ghost"
						size="icon"
						onClick={() => setIsLogoutDialogOpen(true)}
						className="cursor-pointer rounded-full text-muted-foreground hover:text-destructive"
						aria-label="Log out"
					>
						<LogOutIcon className="h-5 w-5" />
					</Button>
				</div>
			</header>

			<LogoutDialog
				isOpen={isLogoutDialogOpen}
				onOpenChange={setIsLogoutDialogOpen}
				onConfirm={handleLogoutConfirm}
			/>
		</>
	);
}
