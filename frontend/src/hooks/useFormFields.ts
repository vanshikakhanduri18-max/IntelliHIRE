import { type ChangeEvent, useState } from "react";

type FieldElement = HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement;

export function useFormFields<T extends Record<string, string>>(initialValues: T | (() => T)) {
  const [values, setValues] = useState<T>(initialValues);

  function bind(name: keyof T & string) {
    return {
      name,
      value: values[name],
      onChange: (event: ChangeEvent<FieldElement>) => setValues((current) => ({ ...current, [name]: event.target.value })),
    };
  }

  return { values, setValues, bind };
}
