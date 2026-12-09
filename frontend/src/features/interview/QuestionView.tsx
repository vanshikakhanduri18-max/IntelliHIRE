import { useCallback } from "react";
import { asApiError } from "../../api/apiError";
import { interviewApi } from "../../api/interviewApi";
import { AsyncContent } from "../../components/feedback/AsyncContent";
import { useApiData } from "../../hooks/useApiData";
import { formatCountdown, formatEnumLabel } from "../../utils/format";
import { AnswerForm } from "./AnswerForm";
import type { SessionViewProps } from "./sessionViewProps";
import { reloadWhenSessionIsStale } from "./staleSession";
import { useCountdown } from "./useCountdown";

export function QuestionView({ session, onSessionChange, onSessionStale }: SessionViewProps) {
  const loadQuestion = useCallback(
    () =>
      interviewApi.getCurrentQuestion(session.id).catch((error: unknown) => {
        reloadWhenSessionIsStale(onSessionStale)(asApiError(error));
        throw error;
      }),
    [session, onSessionStale],
  );
  const question = useApiData(loadQuestion);
  const secondsLeft = useCountdown(question.data, onSessionStale);

  return (
    <AsyncContent state={question}>
      {(current) => (
        <section className="stack">
          <header className="question-header">
            <p>
              Question {current.position} of {current.total_questions}
            </p>
            <p className="countdown" role="timer">
              {secondsLeft === null ? "—" : formatCountdown(secondsLeft)}
            </p>
          </header>
          <p className="muted">
            {current.topic} · {formatEnumLabel(current.difficulty)}
          </p>
          <p className="question-text">{current.question_text}</p>
          <AnswerForm
            key={current.question_id}
            sessionId={session.id}
            questionId={current.question_id}
            onSessionChange={onSessionChange}
            onSessionStale={onSessionStale}
            onQuestionStale={question.reload}
          />
        </section>
      )}
    </AsyncContent>
  );
}
