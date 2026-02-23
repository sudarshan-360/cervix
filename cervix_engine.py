"""
Production-Ready Cervix Cancer Decision Engine
"""

from models import CervixInput, CervixResult, Confidence
from config import (
    PROTOCOL_VERSION,
    CISPLATIN_MIN_CRCL,
    LOCALLY_ADVANCED_STAGES,
    EARLY_STAGES,
)


def evaluate_cervix_case(input_data: CervixInput) -> CervixResult:

    flags = []
    confidence = Confidence.GREEN
    mdt_required = False
    stage = input_data.figo_stage.value

    # ------------------------------------------------
    # STEP 1 — Eligibility
    # ------------------------------------------------
    if input_data.ecog > 2:
        return CervixResult(
            disease_category="Cervical carcinoma",
            figo_stage=stage,
            risk_stratification="Poor performance status (ECOG >2)",
            primary_treatment="MDT discussion required",
            adjuvant_therapy="Individualized",
            radiotherapy="Individualized",
            brachytherapy="Individualized",
            chemotherapy="Individualized",
            rationale="Poor performance status requires individualized planning",
            follow_up="As per MDT",
            confidence=Confidence.RED,
            flags=["Poor performance status"],
            protocol_reference=PROTOCOL_VERSION,
            mdt_required=True,
        )

    # ------------------------------------------------
    # STEP 5 — Metastatic
    # ------------------------------------------------
    if stage == "IVB" or input_data.distant_metastasis:
        return CervixResult(
            disease_category="Metastatic carcinoma cervix",
            figo_stage=stage,
            risk_stratification="Distant metastatic disease",
            primary_treatment="Systemic therapy ± palliative radiotherapy",
            adjuvant_therapy="Not applicable",
            radiotherapy="Palliative RT if symptomatic",
            brachytherapy="Not indicated",
            chemotherapy="Platinum-based chemotherapy ± immunotherapy",
            rationale="Systemic therapy preferred in metastatic disease",
            follow_up="Every 3 months",
            confidence=Confidence.AMBER,
            flags=["Metastatic disease"],
            protocol_reference=PROTOCOL_VERSION,
            mdt_required=True,
        )

    # ------------------------------------------------
    # STEP 3A — Bulky Early Stage (IB3)
    # ------------------------------------------------
    if stage == "IB3":

        chemo = "Weekly cisplatin 40 mg/m² × 5–6 cycles"
        if input_data.creatinine_clearance < CISPLATIN_MIN_CRCL:
            chemo = "Cisplatin contraindicated – consider alternative"
            confidence = Confidence.AMBER
            mdt_required = True
            flags.append("Renal impairment")

        return CervixResult(
            disease_category="Bulky early-stage cervix",
            figo_stage=stage,
            risk_stratification="Tumor >4 cm\nHigh risk for adjuvant therapy post surgery",
            primary_treatment="Definitive concurrent chemoradiation",
            adjuvant_therapy="Not applicable",
            radiotherapy="EBRT pelvis 50 Gy / 25 fractions",
            brachytherapy="HDR ICBT, EQD2 ≥ 80–85 Gy to HR-CTV",
            chemotherapy=chemo,
            rationale="Avoids tri-modality treatment morbidity",
            follow_up="Clinical exam + imaging at 3 months",
            confidence=confidence,
            flags=flags,
            protocol_reference=PROTOCOL_VERSION,
            mdt_required=mdt_required,
        )

    # ------------------------------------------------
    # STEP 3B — Locally Advanced (IIB–IVA)
    # ------------------------------------------------
    if stage in LOCALLY_ADVANCED_STAGES:

        chemo = "Weekly cisplatin 40 mg/m²"
        if input_data.creatinine_clearance < CISPLATIN_MIN_CRCL:
            chemo = "Cisplatin contraindicated – consider alternative"
            confidence = Confidence.AMBER
            mdt_required = True
            flags.append("Renal impairment")

        return CervixResult(
            disease_category="Locally advanced carcinoma cervix",
            figo_stage=stage,
            risk_stratification="Parametrial involvement or nodal disease",
            primary_treatment="Definitive concurrent chemoradiation",
            adjuvant_therapy="Not applicable",
            radiotherapy="Pelvic EBRT 45–50 Gy",
            brachytherapy="Image-guided HDR brachytherapy",
            chemotherapy=chemo,
            rationale="Concurrent chemoradiation is standard for locally advanced disease",
            follow_up="3–6 monthly for 2 years",
            confidence=confidence,
            flags=flags,
            protocol_reference=PROTOCOL_VERSION,
            mdt_required=mdt_required,
        )

    # ------------------------------------------------
    # STEP 2 — Early Stage (IA–IB2)
    # ------------------------------------------------
    if stage in EARLY_STAGES and input_data.tumor_size_cm <= 4:

        risk = "Tumor <4 cm\nNo parametrial involvement\nNode-negative → Low–intermediate risk"

        # Surgery not yet done
        if not input_data.prior_surgery:
            return CervixResult(
                disease_category="Early-stage carcinoma cervix",
                figo_stage=stage,
                risk_stratification=risk,
                primary_treatment="Radical hysterectomy (Type C1) + pelvic lymph node dissection",
                adjuvant_therapy="Based on final histopathology",
                radiotherapy="If Sedlis or high-risk factors present",
                brachytherapy="Not applicable",
                chemotherapy="Not upfront",
                rationale="Surgery preferred for operable early-stage disease",
                follow_up="3–6 monthly for 2 years",
                confidence=Confidence.GREEN,
                flags=flags,
                protocol_reference=PROTOCOL_VERSION,
                mdt_required=False,
            )

        # Post-surgery low risk
        if not any([
            input_data.margins_positive,
            input_data.pelvic_nodes_positive,
            input_data.lvsi_present,
            input_data.parametrial_invasion,
        ]):
            return CervixResult(
                disease_category="Early-stage carcinoma cervix (Post-surgery)",
                figo_stage=stage,
                risk_stratification="No adverse pathological factors",
                primary_treatment="Observation",
                adjuvant_therapy="Not indicated",
                radiotherapy="Not indicated",
                brachytherapy="Not applicable",
                chemotherapy="Not indicated",
                rationale="No Sedlis or high-risk features",
                follow_up="Routine surveillance",
                confidence=Confidence.GREEN,
                flags=flags,
                protocol_reference=PROTOCOL_VERSION,
                mdt_required=False,
            )

        # High-risk
        if (
            input_data.margins_positive
            or input_data.pelvic_nodes_positive
            or input_data.parametrial_invasion
        ):
            return CervixResult(
                disease_category="Early-stage carcinoma cervix (High risk)",
                figo_stage=stage,
                risk_stratification="High-risk pathological features",
                primary_treatment="Postoperative concurrent chemoradiation",
                adjuvant_therapy="Concurrent cisplatin",
                radiotherapy="Pelvic EBRT 45–50 Gy",
                brachytherapy="Not applicable",
                chemotherapy="Weekly cisplatin",
                rationale="High-risk features mandate concurrent chemoradiation",
                follow_up="3–6 monthly",
                confidence=Confidence.GREEN,
                flags=flags,
                protocol_reference=PROTOCOL_VERSION,
                mdt_required=False,
            )

        # Intermediate risk (Sedlis)
        if input_data.lvsi_present:
            return CervixResult(
                disease_category="Early-stage carcinoma cervix (Intermediate risk)",
                figo_stage=stage,
                risk_stratification="Sedlis criteria positive",
                primary_treatment="Postoperative pelvic radiotherapy",
                adjuvant_therapy="Not required",
                radiotherapy="Pelvic EBRT 45–50 Gy",
                brachytherapy="Not applicable",
                chemotherapy="Not required",
                rationale="Sedlis factors warrant adjuvant RT",
                follow_up="Routine surveillance",
                confidence=Confidence.AMBER,
                flags=flags,
                protocol_reference=PROTOCOL_VERSION,
                mdt_required=False,
            )

    # ------------------------------------------------
    # STEP 6 — Symptom Palliation
    # ------------------------------------------------
    if input_data.symptomatic_bleeding:
        return CervixResult(
            disease_category="Symptomatic carcinoma cervix",
            figo_stage=stage,
            risk_stratification="Symptomatic bleeding",
            primary_treatment="Palliative pelvic radiotherapy",
            adjuvant_therapy="Not applicable",
            radiotherapy="Short-course palliative RT",
            brachytherapy="Not applicable",
            chemotherapy="Not indicated",
            rationale="Symptom control priority",
            follow_up="As needed",
            confidence=Confidence.AMBER,
            flags=flags,
            protocol_reference=PROTOCOL_VERSION,
            mdt_required=False,
        )

    # ------------------------------------------------
    # Fallback
    # ------------------------------------------------
    return CervixResult(
        disease_category="Unclassified",
        figo_stage=stage,
        risk_stratification="Outside protocol pathway",
        primary_treatment="MDT discussion required",
        adjuvant_therapy="MDT decision",
        radiotherapy="MDT decision",
        brachytherapy="MDT decision",
        chemotherapy="MDT decision",
        rationale="Case not fitting standard decision tree",
        follow_up="As per MDT",
        confidence=Confidence.RED,
        flags=["Outside pathway"],
        protocol_reference=PROTOCOL_VERSION,
        mdt_required=True,
    )