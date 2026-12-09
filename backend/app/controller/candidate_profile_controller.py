from fastapi import APIRouter

from app.config.dependencies import CandidateId, CandidateProfileDtoDependency
from app.model.data.candidate_profile_data import CandidateProfileData
from app.model.form.candidate_profile_form import CandidateProfileForm

router = APIRouter(prefix="/api/candidate-profiles", tags=["Candidate Profiles"])


@router.get("/me")
def get_my_profile(
    candidate_id: CandidateId, candidate_profile_dto: CandidateProfileDtoDependency
) -> CandidateProfileData:
    return candidate_profile_dto.get_my_profile(candidate_id)


@router.put("/me")
def save_my_profile(
    form: CandidateProfileForm, candidate_id: CandidateId, candidate_profile_dto: CandidateProfileDtoDependency
) -> CandidateProfileData:
    return candidate_profile_dto.save_my_profile(candidate_id, form)
