import { useCallback } from "react";
import { useSearchParams } from "react-router";
import { interviewApi } from "../../api/interviewApi";
import { AsyncContent } from "../../components/feedback/AsyncContent";
import { Button } from "../../components/ui/Button";
import { useApiData } from "../../hooks/useApiData";
import { SessionList } from "../sessions/SessionList";

const HISTORY_PAGE_SIZE = 20;

function readPageNumber(searchParams: URLSearchParams): number {
  const pageNumber = Number(searchParams.get("page") ?? "1");
  return Number.isInteger(pageNumber) && pageNumber > 0 ? pageNumber : 1;
}

export function HistoryPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const pageNumber = readPageNumber(searchParams);
  const loadPage = useCallback(() => interviewApi.listSessions(pageNumber, HISTORY_PAGE_SIZE), [pageNumber]);
  const sessions = useApiData(loadPage);

  function goToPage(page: number) {
    setSearchParams({ page: String(page) });
  }

  return (
    <section className="stack">
      <h1>Interview history</h1>
      <AsyncContent state={sessions}>
        {(page) => (
          <>
            <SessionList sessions={page} />
            <nav className="toolbar" aria-label="History pages">
              {pageNumber > 1 && (
                <Button variant="secondary" onClick={() => goToPage(pageNumber - 1)}>
                  Previous page
                </Button>
              )}
              <span className="muted">Page {pageNumber}</span>
              {page.length === HISTORY_PAGE_SIZE && (
                <Button variant="secondary" onClick={() => goToPage(pageNumber + 1)}>
                  Next page
                </Button>
              )}
            </nav>
          </>
        )}
      </AsyncContent>
    </section>
  );
}
