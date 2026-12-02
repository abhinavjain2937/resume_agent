import pytest
from pydantic import ValidationError

from resume_agent.schemas import (
    AuditReport,
    ClaimCategory,
    ClaimRecord,
    DraftBullet,
    UserProfile,
    VerificationStatus,
)


def test_user_profile_validates_and_filters_approved_claims() -> None:
    profile = UserProfile(
        full_name="Aarav Sharma",
        claims=[
            ClaimRecord(
                claim_id="c1",
                category=ClaimCategory.METRIC,
                description="ROC-AUC 0.997 on TrackML",
                source_reference="github.com/user/trackml",
                verification_status=VerificationStatus.VERIFIED,
                approved_for_resume=True,
            ),
            ClaimRecord(
                claim_id="c2",
                category=ClaimCategory.SKILL,
                description="Kubernetes",
                source_reference="readme",
                verification_status=VerificationStatus.UNVERIFIED,
                approved_for_resume=False,
            ),
        ],
    )
    assert profile.approved_claim_ids() == {"c1"}


def test_user_profile_rejects_duplicate_claim_ids() -> None:
    dup = ClaimRecord(
        claim_id="c1",
        category=ClaimCategory.SKILL,
        description="Python",
        source_reference="resume",
    )
    with pytest.raises(ValidationError, match="Duplicate claim_id"):
        UserProfile(full_name="Aarav", claims=[dup, dup])


def test_draft_bullet_requires_at_least_one_claim_id() -> None:
    with pytest.raises(ValidationError):
        DraftBullet(text="Built a fast API", claim_ids=[])


def test_audit_report_enforces_score_bounds() -> None:
    with pytest.raises(ValidationError):
        AuditReport(passed=False, ats_compatibility_relevance_score=1.5)