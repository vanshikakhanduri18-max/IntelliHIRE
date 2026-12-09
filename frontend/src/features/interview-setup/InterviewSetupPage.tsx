import { interviewApi } from "../../api/interviewApi";
import { AsyncContent } from "../../components/feedback/AsyncContent";
import { useApiData } from "../../hooks/useApiData";
import { InterviewSetupForm } from "./InterviewSetupForm";

export function InterviewSetupPage() {
  const setupOptions = useApiData(interviewApi.getSetupOptions);

  return (
    <section className="stack">
      <h1>New interview</h1>
      <AsyncContent state={setupOptions}>{(options) => <InterviewSetupForm options={options} />}</AsyncContent>
    </section>
  );
}
