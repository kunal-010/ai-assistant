import { Quote } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Logo } from "@/components/ui/logo";
import { useCreateUserMutation } from "@/shared/hooks/api/users";

export default function SignupPage() {
	const [name, setName] = useState("");
	const [email, setEmail] = useState("");
	const [password, setPassword] = useState("");
	const [confirmPassword, setConfirmPassword] = useState("");
	const [validationError, setValidationError] = useState<string | null>(null);
	const navigate = useNavigate();

	const signupMutation = useCreateUserMutation({
		onSuccess: () => {
			toast.success("Account created successfully", {
				description: "You can now log in with your new credentials.",
			});
			navigate("/login");
		},
	});

	const handleSubmit = (e: React.FormEvent) => {
		e.preventDefault();
		setValidationError(null);

		if (password !== confirmPassword) {
			setValidationError("Passwords do not match");
			return;
		}

		signupMutation.mutate({ name, email, password });
	};

	return (
		<div className="flex min-h-screen w-full bg-background overflow-hidden">
			{/* Left Side: Visual/Background */}
			<div className="relative hidden w-1/2 lg:flex flex-col justify-between p-16 overflow-hidden bg-primary text-white">
				{/* Noise Texture Overlay */}
				<div className="absolute inset-0 opacity-[0.03] pointer-events-none mix-blend-overlay bg-noise" />

				{/* Complex Mesh Gradient */}
				<div className="absolute inset-0 overflow-hidden pointer-events-none">
					<div className="absolute top-[-20%] left-[-10%] size-[80%] rounded-full bg-white/20 blur-[120px] animate-pulse duration-[10s]" />
					<div className="absolute bottom-[-20%] right-[-10%] size-[80%] rounded-full bg-black/30 blur-[120px] animate-pulse duration-[15s]" />
					<div className="absolute top-[20%] right-[-20%] size-[50%] rounded-full bg-primary-foreground/10 blur-[100px] animate-pulse duration-[12s]" />
				</div>

				<Logo
					className="relative z-10"
					iconClassName="bg-white/10 border-white/20"
					textClassName="text-white text-3xl"
				/>

				<div className="relative z-10 space-y-8 max-w-xl mb-12 animate-in fade-in slide-in-from-left-12 duration-1000">
					<div className="inline-flex items-center gap-3 px-4 py-2 rounded-full bg-white/10 backdrop-blur-md border border-white/20 text-sm font-medium">
						<Quote className="size-4 text-white/80" />
					</div>
					<h1 className="text-6xl font-serif font-bold leading-[1.1] tracking-tight">
						Start your journey <br />
						<span className="text-white/50 italic font-light font-sans">of self-reflection.</span>
					</h1>
					<p className="text-xl text-white/60 font-light leading-relaxed max-w-md">
						Join our community and begin capturing your daily moments with AI-powered insights.
					</p>
				</div>

				<div className="relative z-10 flex items-center justify-end border-t border-white/10 pt-8 text-white/40 text-xs font-medium tracking-widest uppercase">
					<span>Journal AI © 2026</span>
				</div>
			</div>

			{/* Right Side: Signup Form */}
			<div className="w-full lg:w-1/2 flex items-start pt-12 sm:items-center sm:pt-0 justify-center p-4 sm:p-12 lg:p-20 bg-background relative overflow-y-auto">
				{/* Background Decoration for Mobile */}
				<div className="lg:hidden absolute top-0 inset-x-0 h-32 sm:h-64 bg-primary/70 backdrop-blur-3xl z-0 border-b border-white/10" />

				<div className="w-full max-w-md animate-in fade-in zoom-in-95 duration-700">
					<div className="lg:hidden flex justify-center mb-8 relative z-10">
						<Logo textClassName="text-white" iconClassName="bg-white/10 border-white/20" />
					</div>

					<Card className="border-border/50 shadow-2xl shadow-primary/5 bg-card/60 backdrop-blur-md">
						<CardHeader className="space-y-2 p-5 sm:p-8 pb-0 text-center lg:text-left">
							<CardTitle className="text-2xl sm:text-4xl font-serif font-bold tracking-tight text-foreground">
								Create account
							</CardTitle>
							<CardDescription className="text-muted-foreground text-sm sm:text-lg">
								Please enter your details to get started.
							</CardDescription>
						</CardHeader>

						<CardContent className="p-5 sm:p-8 pt-6 sm:pt-10 space-y-4 sm:space-y-8">
							<form className="space-y-4 sm:space-y-6" onSubmit={handleSubmit}>
								<div className="space-y-2.5">
									<Label htmlFor="name" className="text-base font-medium">
										Full Name
									</Label>
									<Input
										id="name"
										type="text"
										placeholder="John Doe"
										className="h-12 text-base px-4 bg-background border-border focus:ring-2 focus:ring-primary/20 transition-all"
										value={name}
										onChange={(e) => setName(e.target.value)}
										required
										disabled={signupMutation.isPending}
									/>
								</div>

								<div className="space-y-2.5">
									<Label htmlFor="email" className="text-base font-medium">
										Email address
									</Label>
									<Input
										id="email"
										type="email"
										placeholder="name@example.com"
										className="h-12 text-base px-4 bg-background border-border focus:ring-2 focus:ring-primary/20 transition-all"
										value={email}
										onChange={(e) => setEmail(e.target.value)}
										required
										disabled={signupMutation.isPending}
									/>
								</div>

								<div className="space-y-2.5">
									<Label htmlFor="password" className="text-base font-medium">
										Password
									</Label>
									<Input
										id="password"
										type="password"
										placeholder="••••••••"
										className="h-12 text-base px-4 bg-background border-border focus:ring-2 focus:ring-primary/20 transition-all"
										value={password}
										onChange={(e) => setPassword(e.target.value)}
										required
										disabled={signupMutation.isPending}
									/>
								</div>

								<div className="space-y-2.5">
									<Label htmlFor="confirmPassword" className="text-base font-medium">
										Confirm Password
									</Label>
									<Input
										id="confirmPassword"
										type="password"
										placeholder="••••••••"
										className="h-12 text-base px-4 bg-background border-border focus:ring-2 focus:ring-primary/20 transition-all"
										value={confirmPassword}
										onChange={(e) => setConfirmPassword(e.target.value)}
										required
										disabled={signupMutation.isPending}
									/>
								</div>

								{(validationError || signupMutation.isError) && (
									<div className="p-3 text-sm font-medium text-destructive bg-destructive/10 rounded-md animate-in fade-in slide-in-from-top-2">
										{validationError ||
											signupMutation.error?.message ||
											"Something went wrong. Please try again."}
									</div>
								)}

								<Button
									type="submit"
									className="h-12 w-full text-lg font-bold shadow-xl shadow-primary/20 hover:shadow-primary/40 transition-all hover:-translate-y-0.5 active:translate-y-0"
									disabled={signupMutation.isPending}
								>
									{signupMutation.isPending ? "Creating account..." : "Create account"}
								</Button>
							</form>

							<p className="text-center text-muted-foreground font-medium cursor-pointer">
								Already have an account?{" "}
								<Button
									variant="link"
									className="h-auto p-0 font-bold text-primary text-base"
									type="button"
									onClick={() => navigate("/login")}
								>
									Log in
								</Button>
							</p>
						</CardContent>
					</Card>
				</div>
			</div>
		</div>
	);
}
