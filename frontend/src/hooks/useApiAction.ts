import { useState } from "react";
import { type ApiError, asApiError } from "../api/apiError";

interface ApiActionOptions {
  recover?: (error: ApiError) => boolean;
}

export interface ApiAction {
  run: <T>(request: () => Promise<T>) => Promise<T | undefined>;
  isRunning: boolean;
  error: ApiError | null;
}

export function useApiAction({ recover }: ApiActionOptions = {}): ApiAction {
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  async function run<T>(request: () => Promise<T>): Promise<T | undefined> {
    setIsRunning(true);
    setError(null);
    try {
      return await request();
    } catch (caught) {
      const apiError = asApiError(caught);
      if (!recover?.(apiError)) setError(apiError);
      return undefined;
    } finally {
      setIsRunning(false);
    }
  }

  return { run, isRunning, error };
}
