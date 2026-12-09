import { type ApiError, ErrorCode } from "../../api/apiError";

export function reloadWhenSessionIsStale(reloadSession: () => void) {
  return (error: ApiError): boolean => {
    if (!error.hasCode(ErrorCode.SESSION_ALREADY_STARTED, ErrorCode.SESSION_NOT_IN_PROGRESS)) {
      return false;
    }
    reloadSession();
    return true;
  };
}
