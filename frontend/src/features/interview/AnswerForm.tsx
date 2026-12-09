import { type FormEvent, useState } from "react";
import { type ApiError, ErrorCode } from "../../api/apiError";
import { interviewApi } from "../../api/interviewApi";
import type { InterviewSessionData } from "../../api/types";
import { Alert } from "../../components/feedback/Alert";
import { Button } from "../../components/ui/Button";
import { TextAreaField } from "../../components/ui/TextAreaField";
import { useApiAction } from "../../hooks/useApiAction";
import { reloadWhenSessionIsStale } from "./staleSession";

interface AnswerFormProps {
  sessionId: number;
  questionId: number;
  onSessionChange: (session: InterviewSessionData) => void;
  onSessionStale: () => void;
  onQuestionStale: () => void;
}

export function AnswerForm({ sessionId, questionId, onSessionChange, onSessionStale, onQuestionStale }: AnswerFormProps) {
  const [answerText, setAnswerText] = useState("");
  const action = useApiAction({
    recover: (error: ApiError) => {
      if (error.hasCode(ErrorCode.QUESTION_NOT_CURRENT)) {
        onQuestionStale();
        return true;
      }
      return reloadWhenSessionIsStale(onSessionStale)(error);
    },
  });

  async function respond(request: () => Promise<InterviewSessionData>) {
    const session = await action.run(request);
    if (session) {
      onSessionChange(session);
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    respond(() => interviewApi.submitAnswer(sessionId, { question_id: questionId, answer_text: answerText }));
  }

  function handleSkip() {
    respond(() => interviewApi.submitAnswer(sessionId, { question_id: questionId, answer_text: null }));
  }

  function handleEnd() {
    if (window.confirm("End the interview now? Unanswered questions stay unanswered.")) {
      respond(() => interviewApi.endSession(sessionId));
    }
  }

  return (
    <form className="stack" onSubmit={handleSubmit} noValidate>
      <TextAreaField
        label="Your answer"
        rows={10}
        value={answerText}
        onChange={(event) => setAnswerText(event.target.value)}
        error={action.error?.fieldErrors.answer_text}
      />
      <Alert message={action.error?.message} />
      <div className="toolbar">
        <Button type="submit" disabled={action.isRunning}>
          Submit
        </Button>
        <Button variant="secondary" onClick={handleSkip} disabled={action.isRunning}>
          Skip
        </Button>
        <Button variant="danger" onClick={handleEnd} disabled={action.isRunning}>
          End interview
        </Button>
      </div>
    </form>
  );
}
