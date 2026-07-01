"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import {
  Sparkles,
  BarChart3,
  Shield,
  Zap,
  ArrowRight,
  Check,
  Mail,
  Github,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { ThemeToggle } from "@/components/theme-toggle";

const features = [
  {
    icon: BarChart3,
    title: "12 AI Analysis Modules",
    description: "SWOT, market analysis, competitor research, GTM strategy, and more.",
  },
  {
    icon: Shield,
    title: "Investor Readiness Score",
    description: "Get a data-driven score and actionable steps to become investor-ready.",
  },
  {
    icon: Zap,
    title: "Instant PDF Reports",
    description: "Generate professional validation reports you can share with stakeholders.",
  },
];

const pricing = [
  {
    name: "Starter",
    price: "Free",
    features: ["3 startup validations", "Basic AI analysis", "PDF export"],
  },
  {
    name: "Pro",
    price: "$29/mo",
    features: ["Unlimited validations", "All 12 AI modules", "Priority support", "Advanced reports"],
    popular: true,
  },
  {
    name: "Enterprise",
    price: "Custom",
    features: ["Team accounts", "API access", "Custom integrations", "Dedicated support"],
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen">
      {/* Navigation */}
      <nav className="sticky top-0 z-50 border-b bg-background/80 backdrop-blur-sm">
        <div className="container mx-auto flex h-16 items-center justify-between px-4">
          <div className="flex items-center gap-2 font-bold text-lg">
            <Sparkles className="h-6 w-6 text-primary" />
            AI Startup Validator
          </div>
          <div className="hidden md:flex items-center gap-6 text-sm">
            <a href="#features" className="text-muted-foreground hover:text-foreground">Features</a>
            <a href="#pricing" className="text-muted-foreground hover:text-foreground">Pricing</a>
            <a href="#contact" className="text-muted-foreground hover:text-foreground">Contact</a>
          </div>
          <div className="flex items-center gap-2">
            <ThemeToggle />
            <Link href="/login">
              <Button variant="ghost">Login</Button>
            </Link>
            <Link href="/register">
              <Button>Get Started</Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="container mx-auto px-4 py-24 text-center">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <div className="inline-flex items-center gap-2 rounded-full border bg-muted px-4 py-1.5 text-sm mb-6">
            <Sparkles className="h-4 w-4 text-primary" />
            Powered by Gemini AI
          </div>
          <h1 className="text-4xl md:text-6xl font-bold tracking-tight max-w-4xl mx-auto">
            Validate Your Startup Idea with{" "}
            <span className="text-primary">AI-Powered Intelligence</span>
          </h1>
          <p className="mt-6 text-lg text-muted-foreground max-w-2xl mx-auto">
            Get comprehensive analysis across 12 modules — from competitor research to investor
            readiness — in minutes, not weeks.
          </p>
          <div className="mt-8 flex flex-col sm:flex-row gap-4 justify-center">
            <Link href="/register">
              <Button size="lg" className="gap-2">
                Start Validating <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link href="/login">
              <Button size="lg" variant="outline">Sign In</Button>
            </Link>
          </div>
        </motion.div>
      </section>

      {/* Features */}
      <section id="features" className="container mx-auto px-4 py-20">
        <h2 className="text-3xl font-bold text-center mb-4">Everything You Need to Validate</h2>
        <p className="text-muted-foreground text-center mb-12 max-w-xl mx-auto">
          Our AI analyzes every dimension of your startup and delivers actionable insights.
        </p>
        <div className="grid md:grid-cols-3 gap-6">
          {features.map((feature, i) => (
            <motion.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              viewport={{ once: true }}
            >
              <Card className="h-full hover:shadow-lg transition-shadow">
                <CardHeader>
                  <feature.icon className="h-10 w-10 text-primary mb-2" />
                  <CardTitle>{feature.title}</CardTitle>
                  <CardDescription>{feature.description}</CardDescription>
                </CardHeader>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>

      {/* About */}
      <section className="bg-muted/50 py-20">
        <div className="container mx-auto px-4 text-center max-w-3xl">
          <h2 className="text-3xl font-bold mb-4">Built for Founders</h2>
          <p className="text-muted-foreground leading-relaxed">
            AI Startup Validator combines advanced prompt engineering with structured JSON responses
            to deliver consistent, professional-grade analysis. Whether you&apos;re pre-seed or Series A,
            get the insights you need to make confident decisions.
          </p>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="container mx-auto px-4 py-20">
        <h2 className="text-3xl font-bold text-center mb-12">Simple Pricing</h2>
        <div className="grid md:grid-cols-3 gap-6 max-w-5xl mx-auto">
          {pricing.map((plan) => (
            <Card key={plan.name} className={plan.popular ? "border-primary shadow-lg scale-105" : ""}>
              <CardHeader>
                {plan.popular && (
                  <span className="text-xs font-medium text-primary bg-primary/10 px-2 py-1 rounded-full w-fit">
                    Most Popular
                  </span>
                )}
                <CardTitle>{plan.name}</CardTitle>
                <p className="text-3xl font-bold">{plan.price}</p>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {plan.features.map((f) => (
                    <li key={f} className="flex items-center gap-2 text-sm">
                      <Check className="h-4 w-4 text-primary" /> {f}
                    </li>
                  ))}
                </ul>
                <Link href="/register" className="block mt-6">
                  <Button className="w-full" variant={plan.popular ? "default" : "outline"}>
                    Get Started
                  </Button>
                </Link>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* Contact */}
      <section id="contact" className="container mx-auto px-4 py-20 text-center">
        <h2 className="text-3xl font-bold mb-4">Get in Touch</h2>
        <p className="text-muted-foreground mb-6">Questions? We&apos;d love to hear from you.</p>
        <a href="mailto:support@startupvalidator.ai">
          <Button variant="outline" className="gap-2">
            <Mail className="h-4 w-4" /> support@startupvalidator.ai
          </Button>
        </a>
      </section>

      {/* Footer */}
      <footer className="border-t py-8">
        <div className="container mx-auto px-4 flex flex-col md:flex-row items-center justify-between gap-4 text-sm text-muted-foreground">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-primary" />
            © 2026 AI Startup Validator
          </div>
          <div className="flex gap-4">
            <a href="#" className="hover:text-foreground">Privacy</a>
            <a href="#" className="hover:text-foreground">Terms</a>
            <a href="#" className="hover:text-foreground flex items-center gap-1">
              <Github className="h-4 w-4" /> GitHub
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
}
