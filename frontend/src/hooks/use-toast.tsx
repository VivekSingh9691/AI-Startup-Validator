"use client";

import { Toast, ToastClose, ToastDescription, ToastProvider, ToastTitle, ToastViewport } from "@/components/ui/toast";
import { createContext, useCallback, useContext, useState } from "react";

type ToastMessage = { title: string; description?: string; variant?: "default" | "destructive" };

const ToastContext = createContext<{
  toast: (message: ToastMessage) => void;
} | null>(null);

export function ToastContextProvider({ children }: { children: React.ReactNode }) {
  const [messages, setMessages] = useState<(ToastMessage & { id: number })[]>([]);

  const toast = useCallback((message: ToastMessage) => {
    setMessages((prev) => [...prev, { ...message, id: Date.now() }]);
    setTimeout(() => setMessages((prev) => prev.slice(1)), 4000);
  }, []);

  return (
    <ToastContext.Provider value={{ toast }}>
      <ToastProvider>
        {children}
        {messages.map((m) => (
          <Toast key={m.id} variant={m.variant}>
            <div className="grid gap-1">
              <ToastTitle>{m.title}</ToastTitle>
              {m.description && <ToastDescription>{m.description}</ToastDescription>}
            </div>
            <ToastClose />
          </Toast>
        ))}
        <ToastViewport />
      </ToastProvider>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error("useToast must be used within ToastContextProvider");
  return ctx;
}
