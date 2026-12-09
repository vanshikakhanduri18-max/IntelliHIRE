import { type FormEvent, useState } from "react";
import { profileApi } from "../../api/profileApi";
import type { CandidateProfileData } from "../../api/types";
import { Alert } from "../../components/feedback/Alert";
import { Button } from "../../components/ui/Button";
import { TextAreaField } from "../../components/ui/TextAreaField";
import { TextField } from "../../components/ui/TextField";
import { useApiAction } from "../../hooks/useApiAction";
import { useFormFields } from "../../hooks/useFormFields";
import { formatDateTime } from "../../utils/format";
import { toCandidateProfileForm, toProfileFormValues } from "./profileFormValues";

export function ProfileForm({ initialProfile }: { initialProfile: CandidateProfileData | null }) {
  const [savedProfile, setSavedProfile] = useState(initialProfile);
  const [isJustSaved, setIsJustSaved] = useState(false);
  const { values, setValues, bind } = useFormFields(() => toProfileFormValues(initialProfile));
  const action = useApiAction();
  const fieldErrors = action.error?.fieldErrors ?? {};

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsJustSaved(false);
    const profile = await action.run(() => profileApi.saveMine(toCandidateProfileForm(values)));
    if (profile) {
      setSavedProfile(profile);
      setValues(toProfileFormValues(profile));
      setIsJustSaved(true);
    }
  }

  return (
    <form className="stack" onSubmit={handleSubmit} noValidate>
      <p className="muted">Last updated: {formatDateTime(savedProfile?.updated_at ?? null)}</p>
      <Alert message={action.error?.message} />
      <Alert tone="success" message={isJustSaved ? "Profile saved." : null} />
      <div className="form-grid">
        <TextField label="Phone" type="tel" autoComplete="tel" error={fieldErrors.phone} {...bind("phone")} />
        <TextField label="College" error={fieldErrors.college} {...bind("college")} />
        <TextField
          label="Graduation year"
          type="number"
          inputMode="numeric"
          error={fieldErrors.graduation_year}
          {...bind("graduation_year")}
        />
        <TextField
          label="Years of experience"
          type="number"
          inputMode="numeric"
          error={fieldErrors.experience_years}
          {...bind("experience_years")}
        />
        <TextField label="Target role" error={fieldErrors.target_role} {...bind("target_role")} />
        <TextField label="Resume link" type="url" error={fieldErrors.resume_url} {...bind("resume_url")} />
      </div>
      <TextAreaField label="Skills" rows={3} error={fieldErrors.skills} {...bind("skills")} />
      <Button type="submit" disabled={action.isRunning}>
        Save profile
      </Button>
    </form>
  );
}
