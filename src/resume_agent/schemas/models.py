from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class VerificationStatus(str, Enum):
    VERIFIED = "verified"
    USER_PROVIDED = "user_provided"
    DERIVED = "derived"
    UNVERIFIED = "unverified"


class ClaimCategory(str, Enum):
    EXPERIENCE = "experience"
    PROJECT = "project"
    METRIC = "metric"
    SKILL = "skill"
    EDUCATION = "education"
    CERTIFICATION = "certification"


class FailureCategory(str, Enum):
    NONE = "none"
    FACTUALITY_ERROR = "factuality_error"
    LATEX_ERROR = "latex_error"
    LAYOUT_OVERFLOW = "layout_overflow"
    RELEVANCE_GAP = "relevance_gap"
    WRITING_QUALITY = "writing_quality"


# ---------------------------------------------------------------------------
# 1. Profile Intelligence Contracts
# ---------------------------------------------------------------------------
class ClaimRecord(BaseModel):
    """Atomic, provenance-tracked fact about the candidate."""

    claim_id: str = Field(..., min_length=2)
    category: ClaimCategory
    description: str = Field(..., min_length=3)
    source_reference: str = Field(..., min_length=1)
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    verified_at: datetime | None = None
    approved_for_resume: bool = False


class EducationEntry(BaseModel):
    institution: str
    degree: str
    start_date: str = ""
    end_date: str = ""
    gpa: str = ""
    highlights: list[str] = Field(default_factory=list)


class ExperienceEntry(BaseModel):
    company: str
    role: str
    start_date: str
    end_date: str
    location: str = ""
    bullets: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    claim_ids: list[str] = Field(default_factory=list)


class ProjectEntry(BaseModel):
    name: str
    tech_stack: list[str] = Field(default_factory=list)
    url: str = ""
    bullets: list[str] = Field(default_factory=list)
    claim_ids: list[str] = Field(default_factory=list)


class UserProfile(BaseModel):
    """Verified candidate profile persisted in truth_store.json."""

    profile_version: str = "1.0"
    full_name: str = Field(..., min_length=1)
    email: str = ""
    phone: str = ""
    location: str = ""
    github_url: str = ""
    linkedin_url: str = ""
    summary: str = ""
    skills: list[str] = Field(default_factory=list)
    education: list[EducationEntry] = Field(default_factory=list)
    experiences: list[ExperienceEntry] = Field(default_factory=list)
    projects: list[ProjectEntry] = Field(default_factory=list)
    claims: list[ClaimRecord] = Field(default_factory=list)

    @field_validator("claims")
    @classmethod
    def ensure_unique_claim_ids(cls, claims: list[ClaimRecord]) -> list[ClaimRecord]:
        ids = [c.claim_id for c in claims]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate claim_id detected in UserProfile.claims")
        return claims

    def approved_claim_ids(self) -> set[str]:
        return {c.claim_id for c in self.claims if c.approved_for_resume}


# ---------------------------------------------------------------------------
# 2. Job Intelligence Contracts
# ---------------------------------------------------------------------------
class JobTarget(BaseModel):
    """Raw input describing the target role."""

    company: str = ""
    role_title: str = Field(..., min_length=1)
    raw_jd: str = ""
    job_url: str = ""
    page_mode: Literal["1_page_cv", "2_page_resume"] = "1_page_cv"


class JobAnalysis(BaseModel):
    """Structured, weighted requirements extracted from JobTarget."""

    company: str = ""
    role_title: str
    mandatory_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    action_verbs: list[str] = Field(default_factory=list)
    domain_terms: list[str] = Field(default_factory=list)
    requirement_weights: dict[str, float] = Field(default_factory=dict)
    is_inferred_from_company_role: bool = False


# ---------------------------------------------------------------------------
# 3. Matching & Recommendation Contracts
# ---------------------------------------------------------------------------
class RankedItem(BaseModel):
    item_name: str
    item_type: Literal["project", "experience"]
    lexical_score: float = Field(ge=0.0, le=1.0)
    semantic_score: float = Field(ge=0.0, le=1.0)
    combined_score: float = Field(ge=0.0, le=1.0)
    supporting_claim_ids: list[str] = Field(default_factory=list)
    explanation: str = ""


class MatchReport(BaseModel):
    ranked_items: list[RankedItem] = Field(default_factory=list)
    matched_skills: list[str] = Field(default_factory=list)
    missing_qualifications: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# 4. AI Resume Writer Contracts
# ---------------------------------------------------------------------------
class DraftBullet(BaseModel):
    text: str = Field(..., min_length=5)
    claim_ids: list[str] = Field(..., min_length=1)
    transformation_notes: str = ""


class DraftExperience(BaseModel):
    company: str
    role: str
    start_date: str
    end_date: str
    location: str = ""
    bullets: list[DraftBullet] = Field(default_factory=list)


class DraftProject(BaseModel):
    name: str
    tech_stack: list[str] = Field(default_factory=list)
    url: str = ""
    bullets: list[DraftBullet] = Field(default_factory=list)


class ResumeDraft(BaseModel):
    """Structured resume content before LaTeX rendering."""

    full_name: str
    email: str = ""
    phone: str = ""
    location: str = ""
    github_url: str = ""
    linkedin_url: str = ""
    summary: str = ""
    skills: dict[str, list[str]] = Field(default_factory=dict)
    education: list[EducationEntry] = Field(default_factory=list)
    experiences: list[DraftExperience] = Field(default_factory=list)
    projects: list[DraftProject] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# 5. Document, Compiler & Critic Contracts
# ---------------------------------------------------------------------------
class RenderResult(BaseModel):
    tex_content: str
    tex_path: str = ""
    escaping_warnings: list[str] = Field(default_factory=list)


class CompilationResult(BaseModel):
    success: bool
    pdf_path: str = ""
    page_count: int = 0
    compiler_logs: str = ""
    duration_ms: int = 0


class AuditReport(BaseModel):
    """Independent evaluation output across all 5 critics."""

    passed: bool
    failure_category: FailureCategory = FailureCategory.NONE
    recommended_target_stage: str = ""
    page_count: int = 0
    target_pages: int = 1
    ats_compatibility_relevance_score: float = Field(default=0.0, ge=0.0, le=1.0)
    factuality_violations: list[str] = Field(default_factory=list)
    relevance_gaps: list[str] = Field(default_factory=list)
    writing_issues: list[str] = Field(default_factory=list)
    layout_issues: list[str] = Field(default_factory=list)
    pdf_ats_issues: list[str] = Field(default_factory=list)
    feedback: str = ""