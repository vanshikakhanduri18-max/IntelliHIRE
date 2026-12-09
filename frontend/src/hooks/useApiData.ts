import { useCallback, useEffect, useState } from "react";
import { type ApiError, asApiError } from "../api/apiError";

interface LoadResult<T> {
  load: () => Promise<T>;
  version: number;
  data?: T;
  error?: ApiError;
}

export interface ApiData<T> {
  data: T | undefined;
  error: ApiError | undefined;
  isLoading: boolean;
  reload: () => void;
  replace: (data: T) => void;
}

export function useApiData<T>(load: () => Promise<T>): ApiData<T> {
  const [version, setVersion] = useState(0);
  const [result, setResult] = useState<LoadResult<T> | null>(null);

  useEffect(() => {
    let isCurrent = true;
    load().then(
      (data) => {
        if (isCurrent) setResult({ load, version, data });
      },
      (error: unknown) => {
        if (isCurrent) setResult({ load, version, error: asApiError(error) });
      },
    );
    return () => {
      isCurrent = false;
    };
  }, [load, version]);

  const reload = useCallback(() => setVersion((current) => current + 1), []);
  const isSameSource = result?.load === load;
  const isLatest = isSameSource && result.version === version;

  return {
    data: isSameSource ? result.data : undefined,
    error: isLatest ? result.error : undefined,
    isLoading: !isLatest,
    reload,
    replace: (data: T) => setResult({ load, version, data }),
  };
}
