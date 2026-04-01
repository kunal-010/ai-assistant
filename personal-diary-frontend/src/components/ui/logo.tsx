import { NotebookPen } from "lucide-react";
import { cn } from "@/lib/utils";

interface LogoProps {
	className?: string;
	iconClassName?: string;
	textClassName?: string;
	withText?: boolean;
}

export const Logo = ({ className, iconClassName, textClassName, withText = true }: LogoProps) => {
	return (
		<div className={cn("flex items-center gap-3 group", className)}>
			<div
				className={cn(
					"relative flex items-center justify-center size-10 sm:size-12 rounded-2xl transition-all duration-500",
					"bg-primary/10 border border-primary/20 shadow-xl",
					"backdrop-blur-xl group-hover:scale-110 group-hover:border-primary/40",
					iconClassName,
				)}
			>
				<NotebookPen className="size-5 sm:size-6 text-primary stroke-[1.5] drop-shadow-sm" />
				<div className="absolute inset-0 bg-primary/5 blur-2xl rounded-full -z-10 opacity-0 group-hover:opacity-100 transition-opacity duration-1000" />
			</div>
			{withText && (
				<span
					className={cn(
						"text-xl sm:text-2xl font-bold tracking-tight text-foreground font-serif",
						textClassName,
					)}
				>
					Journal AI
				</span>
			)}
		</div>
	);
};
