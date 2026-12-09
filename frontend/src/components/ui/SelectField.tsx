import type { SelectHTMLAttributes } from "react";
import { FormField } from "./FormField";

export interface SelectOption {
  value: string;
  label: string;
}

interface SelectFieldProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label: string;
  options: SelectOption[];
  error?: string;
}

export function SelectField({ label, options, error, ...selectProps }: SelectFieldProps) {
  return (
    <FormField
      label={label}
      error={error}
      renderControl={(control) => (
        <select {...selectProps} {...control}>
          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      )}
    />
  );
}
