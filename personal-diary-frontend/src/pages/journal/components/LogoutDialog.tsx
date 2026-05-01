import { Button } from "@/components/ui/button";
import {
	Dialog,
	DialogContent,
	DialogDescription,
	DialogFooter,
	DialogHeader,
	DialogTitle,
} from "@/components/ui/dialog";
import { TriangleAlertIcon } from "lucide-react";

export interface LogoutDialogProps {
	isOpen: boolean;
	onOpenChange: (open: boolean) => void;
	onConfirm: () => void;
}

export function LogoutDialog({ isOpen, onOpenChange, onConfirm }: LogoutDialogProps) {
	return (
		<Dialog open={isOpen} onOpenChange={onOpenChange}>
			<DialogContent className="max-w-md overflow-hidden p-0 sm:p-0 bg-background" showCloseButton={false}>
				<div className="relative">
					<div className="absolute inset-x-0 top-0 h-24 from-destructive/15 via-warning/10 to-transparent" />
					<div className="relative px-6 pb-5 pt-6 sm:px-7 sm:pt-7">
						<div className="mb-4 flex size-12 items-center justify-center rounded-2xl border border-destructive/20 bg-destructive/10 text-destructive">
							<TriangleAlertIcon className="size-5" />
						</div>
						<DialogHeader className="space-y-2">
							<DialogTitle>Log out of Journal AI?</DialogTitle>
							<DialogDescription>
								You&apos;ll need to sign in again to access your journal and saved thoughts.
							</DialogDescription>
						</DialogHeader>
					</div>
				</div>

				<div className="border-t border-border/60 bg-background/95 px-6 py-4 sm:px-4">
					<DialogFooter>
						<Button type="button" variant="outline" className="cursor-pointer" onClick={() => onOpenChange(false)}>
							Cancel
						</Button>
						<Button type="button" variant="destructive" className="cursor-pointer" onClick={onConfirm}>
							Log out
						</Button>
					</DialogFooter>
				</div>
			</DialogContent>
		</Dialog>
	);
}
