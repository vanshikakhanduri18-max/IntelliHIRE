interface AlertProps {
  message: string | null | undefined;
  tone?: "error" | "success";
}

export function Alert({ message, tone = "error" }: AlertProps) {
  if (!message) {
    return null;
  }
  return (
    <p className={`alert alert--${tone}`} role={tone === "error" ? "alert" : "status"}>
      {message}
    </p>
  );
}
