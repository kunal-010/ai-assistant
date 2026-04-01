import { BookOpenIcon, MoonIcon, SunIcon } from "lucide-react";
import { useTheme } from "next-themes";
import { Button } from "@/components/ui/button";

export function LandingHeader() {
	const { theme, setTheme } = useTheme();

	const toggleTheme = () => {
		setTheme(theme === "dark" ? "light" : "dark");
	};

	return (
		<header className="flex items-center justify-between mb-6 sm:mb-12">
			<div className="flex items-center gap-3 text-primary/80">
				<BookOpenIcon className="w-5 h-5 sm:w-6 sm:h-6" />
				<span className="text-xs sm:text-sm font-medium tracking-widest uppercase opacity-70">
					Journal AI
				</span>
			</div>
			<Button variant="ghost" size="icon" onClick={toggleTheme} className="rounded-full">
				{theme === "dark" ? <SunIcon className="w-5 h-5" /> : <MoonIcon className="w-5 h-5" />}
			</Button>
		</header>
	);
}
