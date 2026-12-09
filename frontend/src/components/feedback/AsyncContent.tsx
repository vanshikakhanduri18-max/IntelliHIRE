import type { ReactNode } from "react";
import type { ApiData } from "../../hooks/useApiData";
import { Alert } from "./Alert";
import { Loading } from "./Loading";

interface AsyncContentProps<T> {
  state: ApiData<T>;
  children: (data: T) => ReactNode;
}

export function AsyncContent<T>({ state, children }: AsyncContentProps<T>) {
  if (state.data !== undefined) {
    return children(state.data);
  }
  if (state.error) {
    return <Alert message={state.error.message} />;
  }
  return <Loading />;
}
