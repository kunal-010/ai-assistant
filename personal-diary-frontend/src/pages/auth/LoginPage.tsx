import { Quote } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Logo } from "@/components/ui/logo";
import { setAccessToken, setRefreshToken } from "@/shared/api/client";
import { useLoginMutation } from "@/shared/hooks/api/auth";

export default function LoginPage() {
	const [email, setEmail] = useState("");
	const [password, setPassword] = useState("");
	const navigate = useNavigate();

	const loginMutation = useLoginMutation({
		onSuccess: (data) => {
			setAccessToken(data.access_token);
			setRefreshToken(data.refresh_token);
			toast.success("Login successful", {
				description: "You are now logged in.",
			});
			navigate("/journal");
		},
		onError: (error) => {
			toast.error("Login failed", {
				description: error.message,
			});
		},
	});

	const handleSubmit = (e: React.FormEvent) => {
		e.preventDefault();
		loginMutation.mutate({ email, password });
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
						Capture your thoughts, <br />
						<span className="text-white/50 italic font-light font-sans">one day at a time.</span>
					</h1>
					<p className="text-xl text-white/60 font-light leading-relaxed max-w-md">
						Join thousands of people who use Journal AI to reflect, grow, and document their life's
						journey with the power of AI.
					</p>
				</div>

				<div className="relative z-10 flex items-center justify-end border-t border-white/10 pt-8 text-white/40 text-xs font-medium tracking-widest uppercase">
					<span>Journal AI © 2026</span>
				</div>
			</div>

			{/* Right Side: Login Form */}
			<div className="w-full lg:w-1/2 flex items-start pt-12 sm:items-center sm:pt-0 justify-center p-4 sm:p-12 lg:p-20 bg-background relative overflow-y-auto">
				{/* Background Decoration for Mobile - Gradient instead of solid color for premium feel */}
				<div className="lg:hidden absolute top-0 inset-x-0 h-32 sm:h-64 bg-primary/70 backdrop-blur-3xl z-0 border-b border-white/10" />

				<div className="w-full max-w-md animate-in fade-in zoom-in-95 duration-700">
					<div className="lg:hidden flex justify-center mb-8 relative z-10">
						<Logo textClassName="text-white" iconClassName="bg-white/10 border-white/20" />
					</div>

					<Card className="border-border/50 shadow-2xl shadow-primary/5 bg-card/60 backdrop-blur-md">
						<CardHeader className="space-y-2 p-5 sm:p-8 pb-0 text-center lg:text-left">
							<CardTitle className="text-2xl sm:text-4xl font-serif font-bold tracking-tight text-foreground">
								Welcome back
							</CardTitle>
							<CardDescription className="text-muted-foreground text-sm sm:text-lg">
								Please enter your details to sign in.
							</CardDescription>
						</CardHeader>

						<CardContent className="p-5 sm:p-8 pt-6 sm:pt-10 space-y-4 sm:space-y-8">
							<form className="space-y-4 sm:space-y-6" onSubmit={handleSubmit}>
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
										disabled={loginMutation.isPending}
									/>
								</div>

								<div className="space-y-2.5">
									<div className="flex items-center justify-between">
										<Label htmlFor="password" className="text-base font-medium">
											Password
										</Label>
										{/* TODO: to be implemented */}
										{/* <Button variant="link" className="h-auto p-0 font-medium text-primary/80 hover:text-primary" type="button">
											Forgot password?
										</Button> */}
									</div>
									<Input
										id="password"
										type="password"
										placeholder="••••••••"
										className="h-12 text-base px-4 bg-background border-border focus:ring-2 focus:ring-primary/20 transition-all"
										value={password}
										onChange={(e) => setPassword(e.target.value)}
										required
										disabled={loginMutation.isPending}
									/>
								</div>

								{loginMutation.isError && (
									<div className="p-3 text-sm font-medium text-destructive bg-destructive/10 rounded-md animate-in fade-in slide-in-from-top-2">
										{loginMutation.error.message || "Login failed. Please check your credentials."}
									</div>
								)}

								<Button
									type="submit"
									className="h-12 w-full text-lg font-bold shadow-xl shadow-primary/20 hover:shadow-primary/40 transition-all hover:-translate-y-0.5 active:translate-y-0"
									disabled={loginMutation.isPending}
								>
									{loginMutation.isPending ? "Signing in..." : "Sign in"}
								</Button>
							</form>

							<p className="text-center text-muted-foreground font-medium">
								Don't have an account?{" "}
								<Button
									variant="link"
									className="h-auto p-0 font-bold text-primary text-base cursor-pointer"
									type="button"
									onClick={() => navigate("/signup")}
								>
									Create one for free
								</Button>
							</p>
						</CardContent>
					</Card>
				</div>
			</div>
		</div>
	);
}
