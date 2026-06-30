import { AlertTriangle, Loader2 } from "lucide-react";

export function LoadingOverlay({ message = "Computing on Earth Engine…" }: { message?: string }) {
  return (
    <div className="absolute inset-0 z-20 flex items-center justify-center bg-slate-900/60 backdrop-blur-sm">
      <div className="flex items-center gap-3 rounded-lg bg-slate-800 px-5 py-3 border border-slate-700">
        <Loader2 className="h-5 w-5 animate-spin text-leaf-400" />
        <span className="text-sm text-slate-200">{message}</span>
      </div>
    </div>
  );
}

export function ErrorBanner({ error }: { error: unknown }) {
  const msg =
    (error as any)?.response?.data?.detail?.message ||
    (error as any)?.response?.data?.detail ||
    (error as any)?.message ||
    String(error);
  return (
    <div className="flex items-start gap-2 rounded-lg border border-amber-600/50 bg-amber-950/40 px-4 py-3 text-sm text-amber-200">
      <AlertTriangle className="h-4 w-4 mt-0.5 shrink-0" />
      <div>
        <div className="font-medium">Could not complete the request</div>
        <div className="text-amber-300/80 text-xs mt-1 break-words">
          {typeof msg === "string" ? msg : JSON.stringify(msg)}
        </div>
      </div>
    </div>
  );
}

export function EmptyState({ message }: { message: string }) {
  return (
    <div className="flex h-full items-center justify-center text-slate-500 text-sm">
      {message}
    </div>
  );
}
