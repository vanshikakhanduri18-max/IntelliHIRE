import type { TextareaHTMLAttributes } from "react";
import { FormField } from "./FormField";

interface TextAreaFieldProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  label: string;
  error?: string;
}

export function TextAreaField({ label, error, ...textAreaProps }: TextAreaFieldProps) {
  return (
    <FormField label={label} error={error} renderControl={(control) => <textarea {...textAreaProps} {...control} />} />
  );
}
