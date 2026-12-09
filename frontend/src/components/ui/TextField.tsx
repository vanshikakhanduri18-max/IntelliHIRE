import type { InputHTMLAttributes } from "react";
import { FormField } from "./FormField";

interface TextFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string;
  error?: string;
}

export function TextField({ label, error, ...inputProps }: TextFieldProps) {
  return <FormField label={label} error={error} renderControl={(control) => <input {...inputProps} {...control} />} />;
}
