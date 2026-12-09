import { ApiError, ErrorCode } from "../../api/apiError";
import { profileApi } from "../../api/profileApi";
import { AsyncContent } from "../../components/feedback/AsyncContent";
import { useApiData } from "../../hooks/useApiData";
import { ProfileForm } from "./ProfileForm";

function loadProfile() {
  return profileApi.getMine().catch((error: unknown) => {
    if (error instanceof ApiError && error.hasCode(ErrorCode.PROFILE_NOT_FOUND)) {
      return null;
    }
    throw error;
  });
}

export function ProfilePage() {
  const profile = useApiData(loadProfile);

  return (
    <section className="stack">
      <h1>Profile</h1>
      <AsyncContent state={profile}>{(saved) => <ProfileForm initialProfile={saved} />}</AsyncContent>
    </section>
  );
}
