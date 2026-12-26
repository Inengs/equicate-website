import type { ReactNode } from "react";

export function FormMessage({ children }: { children: ReactNode }) {
  return <p className="form-message" role="alert">{children}</p>;
}

export function SuccessMessage({ children }: { children: ReactNode }) {
  return <p className="success-message" role="status">{children}</p>;
}
