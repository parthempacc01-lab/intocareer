from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import (
    ApplicationChecklistItem,
    CompanyPrepPlan,
    EligibilityProfile,
    OfferComparison,
    PlacementPrepItem,
    SkillGapRecommendation,
    User,
)
from app.phase2_schemas import (
    ApplicationChecklistItemIn,
    ApplicationChecklistItemOut,
    ApplicationChecklistItemUpdate,
    CompanyPrepPlanIn,
    CompanyPrepPlanOut,
    EligibilityCheckOut,
    EligibilityCheckRequest,
    EligibilityProfileIn,
    EligibilityProfileOut,
    OfferComparisonIn,
    OfferComparisonOut,
    PlacementPrepItemIn,
    PlacementPrepItemOut,
    PlacementPrepItemUpdate,
    SkillGapRecommendationIn,
    SkillGapRecommendationOut,
    SkillGapRecommendationUpdate,
)

router = APIRouter(prefix="/api/readiness", tags=["Placement Readiness"])

ELIGIBILITY_DISCLAIMER = (
    "This eligibility check is an estimate based on the information provided. "
    "It is not an employer decision and does not guarantee an interview or offer."
)


@router.get("/eligibility/profile", response_model=EligibilityProfileOut)
def get_eligibility_profile(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    prof = db.query(EligibilityProfile).filter(EligibilityProfile.user_id == user.id).first()
    if not prof:
        prof = EligibilityProfile(user_id=user.id)
        db.add(prof)
        db.commit()
        db.refresh(prof)
    return prof


@router.put("/eligibility/profile", response_model=EligibilityProfileOut)
def upsert_eligibility_profile(
    payload: EligibilityProfileIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    prof = db.query(EligibilityProfile).filter(EligibilityProfile.user_id == user.id).first()
    if not prof:
        prof = EligibilityProfile(user_id=user.id)
        db.add(prof)
    for k, v in payload.model_dump().items():
        setattr(prof, k, v)
    db.commit()
    db.refresh(prof)
    return prof


@router.post("/eligibility/check", response_model=EligibilityCheckOut)
def check_eligibility(
    criteria: EligibilityCheckRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    prof = db.query(EligibilityProfile).filter(EligibilityProfile.user_id == user.id).first()
    if not prof:
        return EligibilityCheckOut(
            status="Possibly eligible / missing information",
            reasons=["Eligibility profile has not been filled out yet."],
            disclaimer=ELIGIBILITY_DISCLAIMER,
        )

    reasons: List[str] = []
    missing = False
    ineligible = False

    if criteria.allowed_graduation_years:
        if prof.graduation_year is None:
            missing = True
            reasons.append("Graduation year is missing from your profile.")
        elif prof.graduation_year not in criteria.allowed_graduation_years:
            ineligible = True
            reasons.append(f"Graduation year {prof.graduation_year} is outside {criteria.allowed_graduation_years}.")

    if criteria.allowed_degrees:
        if not prof.degree.strip():
            missing = True
            reasons.append("Degree is missing from your profile.")
        elif prof.degree.strip().lower() not in [d.strip().lower() for d in criteria.allowed_degrees]:
            ineligible = True
            reasons.append(f"Degree '{prof.degree}' does not match required degrees.")

    if criteria.allowed_branches:
        if not prof.branch.strip():
            missing = True
            reasons.append("Branch/field of study is missing from your profile.")
        elif prof.branch.strip().lower() not in [b.strip().lower() for b in criteria.allowed_branches]:
            ineligible = True
            reasons.append(f"Branch '{prof.branch}' does not match required branches.")

    if criteria.min_cgpa_or_percentage is not None:
        if prof.cgpa_or_percentage is None:
            missing = True
            reasons.append("CGPA/percentage is missing from your profile.")
        elif prof.cgpa_or_percentage < criteria.min_cgpa_or_percentage:
            ineligible = True
            reasons.append(f"CGPA/percentage {prof.cgpa_or_percentage} is below {criteria.min_cgpa_or_percentage}.")

    if criteria.max_active_backlogs is not None and prof.active_backlogs > criteria.max_active_backlogs:
        ineligible = True
        reasons.append(f"Active backlogs ({prof.active_backlogs}) exceed maximum allowed ({criteria.max_active_backlogs}).")

    if criteria.min_experience_years is not None and prof.experience_years < criteria.min_experience_years:
        ineligible = True
        reasons.append(f"Experience ({prof.experience_years} yrs) is below {criteria.min_experience_years} yrs.")

    if criteria.required_work_mode.strip():
        modes = [m.lower() for m in (prof.work_modes or [])]
        if not modes:
            missing = True
            reasons.append("Preferred work modes are not set.")
        elif criteria.required_work_mode.strip().lower() not in modes:
            ineligible = True
            reasons.append(f"Work mode '{criteria.required_work_mode}' is not in your preferences.")

    if criteria.required_location.strip():
        locs = [l.lower() for l in (prof.preferred_locations or [])]
        if not locs:
            missing = True
            reasons.append("Preferred locations are not set.")
        elif criteria.required_location.strip().lower() not in locs and "remote" not in locs:
            ineligible = True
            reasons.append(f"Location '{criteria.required_location}' is not in your preferred locations.")

    if ineligible:
        status_label = "Not eligible"
    elif missing:
        status_label = "Possibly eligible / missing information"
    else:
        status_label = "Eligible"
        reasons.append("All configured criteria match your profile.")

    return EligibilityCheckOut(status=status_label, reasons=reasons, disclaimer=ELIGIBILITY_DISCLAIMER)


# --- Skill-Gap Recommendations ---
@router.get("/skill-recommendations", response_model=List[SkillGapRecommendationOut])
def list_skill_recommendations(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(SkillGapRecommendation).filter(SkillGapRecommendation.user_id == user.id).all()


@router.post("/skill-recommendations", response_model=SkillGapRecommendationOut, status_code=status.HTTP_201_CREATED)
def create_skill_recommendation(
    payload: SkillGapRecommendationIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = SkillGapRecommendation(user_id=user.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/skill-recommendations/{item_id}", response_model=SkillGapRecommendationOut)
def update_skill_recommendation(
    item_id: int,
    payload: SkillGapRecommendationUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = db.query(SkillGapRecommendation).filter(SkillGapRecommendation.id == item_id, SkillGapRecommendation.user_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    item.status = payload.status
    db.commit()
    db.refresh(item)
    return item


# --- Placement Prep Tracker ---
@router.get("/prep", response_model=List[PlacementPrepItemOut])
def list_prep_items(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(PlacementPrepItem).filter(PlacementPrepItem.user_id == user.id).all()


@router.post("/prep", response_model=PlacementPrepItemOut, status_code=status.HTTP_201_CREATED)
def create_prep_item(payload: PlacementPrepItemIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = PlacementPrepItem(user_id=user.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/prep/{item_id}", response_model=PlacementPrepItemOut)
def update_prep_item(
    item_id: int,
    payload: PlacementPrepItemUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = db.query(PlacementPrepItem).filter(PlacementPrepItem.id == item_id, PlacementPrepItem.user_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Prep item not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/prep/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prep_item(item_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.query(PlacementPrepItem).filter(PlacementPrepItem.id == item_id, PlacementPrepItem.user_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Prep item not found")
    db.delete(item)
    db.commit()


# --- Company Prep Plans ---
@router.get("/company-plans", response_model=List[CompanyPrepPlanOut])
def list_company_plans(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(CompanyPrepPlan).filter(CompanyPrepPlan.user_id == user.id).all()


@router.post("/company-plans", response_model=CompanyPrepPlanOut, status_code=status.HTTP_201_CREATED)
def create_company_plan(payload: CompanyPrepPlanIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    plan = CompanyPrepPlan(user_id=user.id, **payload.model_dump())
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


@router.delete("/company-plans/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_company_plan(plan_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    plan = db.query(CompanyPrepPlan).filter(CompanyPrepPlan.id == plan_id, CompanyPrepPlan.user_id == user.id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Company prep plan not found")
    db.delete(plan)
    db.commit()


# --- Application Checklists ---
@router.get("/checklists", response_model=List[ApplicationChecklistItemOut])
def list_checklist_items(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(ApplicationChecklistItem).filter(ApplicationChecklistItem.user_id == user.id).all()


@router.post("/checklists", response_model=ApplicationChecklistItemOut, status_code=status.HTTP_201_CREATED)
def create_checklist_item(payload: ApplicationChecklistItemIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = ApplicationChecklistItem(user_id=user.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/checklists/{item_id}", response_model=ApplicationChecklistItemOut)
def update_checklist_item(
    item_id: int,
    payload: ApplicationChecklistItemUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = db.query(ApplicationChecklistItem).filter(ApplicationChecklistItem.id == item_id, ApplicationChecklistItem.user_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Checklist item not found")
    item.is_checked = payload.is_checked
    db.commit()
    db.refresh(item)
    return item


# --- Offer Comparison ---
@router.get("/offers", response_model=List[OfferComparisonOut])
def list_offers(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(OfferComparison).filter(OfferComparison.user_id == user.id).all()


@router.post("/offers", response_model=OfferComparisonOut, status_code=status.HTTP_201_CREATED)
def create_offer(payload: OfferComparisonIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    offer = OfferComparison(user_id=user.id, **payload.model_dump())
    db.add(offer)
    db.commit()
    db.refresh(offer)
    return offer


@router.delete("/offers/{offer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_offer(offer_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    offer = db.query(OfferComparison).filter(OfferComparison.id == offer_id, OfferComparison.user_id == user.id).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    db.delete(offer)
    db.commit()
