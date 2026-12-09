import { type ReactNode, useId } from "react";

export interface FieldControlProps {
  id: string;
  "aria-invalid"?: true;
  "aria-describedby"?: string;
}

interface FormFieldProps {
  label: string;
  error?: string;
  renderControl: (control: FieldControlProps) => ReactNode;
}

export function FormField({ label, error, renderControl }: FormFieldProps) {
  const id = useId();
  const errorId = `${id}-error`;
  const control: FieldControlProps = error ? { id, "aria-invalid": true, "aria-describedby": errorId } : { id };

  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      {renderControl(control)}
      {error && (
        <p id={errorId} className="field__error">
          {error}
        </p>
      )}
    </div>
  );
}
