export default function HomePage() {
	return (
		<div className="flex flex-col items-center justify-center min-h-screen bg-neutral-50 dark:bg-neutral-900">
			<h1 className="text-4xl font-bold text-neutral-900 dark:text-neutral-100 mb-4">
				Welcome to Personal Diary
			</h1>
			<p className="text-lg text-neutral-600 dark:text-neutral-400 mb-8">
				Your safe space to reflect and grow.
			</p>
			<div className="flex gap-4">
				<a
					href="/login"
					className="px-6 py-2 bg-primary text-primary-foreground rounded-lg hover:opacity-90 transition-opacity"
				>
					Login
				</a>
				<a
					href="/journal"
					className="px-6 py-2 bg-secondary text-secondary-foreground rounded-lg hover:bg-secondary/80 transition-colors"
				>
					Go to Journal
				</a>
			</div>
		</div>
	);
}
