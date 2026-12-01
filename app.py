"""
TBI Prognosis Calculator (educational only)

Based on the IMPACT core model:
Steyerberg EW et al. (2008). Predicting outcome after traumatic brain injury:
development and international validation of prognostic scores based on
admission characteristics. PLoS Medicine 5(8): e165.
https://doi.org/10.1371/journal.pmed.0050165

NOT FOR CLINICAL USE.
"""

import math
import streamlit as st

# ---------------------------------------------------------------
# Score chart for the IMPACT core model.

# ---------------------------------------------------------------
AGE_POINTS = [  # (upper age limit, points)
    (29, 0),
    (39, 1),
    (49, 2),
    (59, 3),
    (69, 4),
    (200, 5),
]

MOTOR_POINTS = {
    "1 – None": 6,
    "2 – Extension": 6,
    "3 – Abnormal flexion": 4,
    "4 – Normal flexion / withdrawal": 2,
    "5 or 6 – Localizes / obeys commands": 0,
    "Untestable / missing": 3,
}

PUPIL_POINTS = {
    "Both pupils react": 0,
    "One pupil reacts": 2,
    "Neither pupil reacts": 4,
}

# Linear predictors from the paper (Figure 1 caption):
#   mortality:           LP = -2.55 + 0.275 x sum score
#   unfavorable outcome: LP = -1.62 + 0.299 x sum score
# Probability = 1 / (1 + e^-LP)
MORTALITY = (-2.55, 0.275)
UNFAVORABLE = (-1.62, 0.299)


def age_points(age: int) -> int:
    for limit, points in AGE_POINTS:
        if age <= limit:
            return points
    return AGE_POINTS[-1][1]


def probability(score: int, intercept: float, slope: float) -> float:
    lp = intercept + slope * score
    return 1 / (1 + math.exp(-lp))


# ---------------------------------------------------------------
# The app
# ---------------------------------------------------------------
st.set_page_config(page_title="TBI Prognosis Calculator", page_icon="🧠")

st.title("TBI Prognosis Calculator")
st.caption("Based on the IMPACT core model (Steyerberg et al., 2008)")

st.warning(
    "Educational use only. This tool is not for clinical decisions "
    "and has not been validated for this setting."
)

st.subheader("Patient details on admission")

age = st.number_input("Age (years)", min_value=14, max_value=100, value=35, step=1)
motor = st.selectbox("GCS motor score", list(MOTOR_POINTS.keys()))
pupils = st.selectbox("Pupillary reactivity", list(PUPIL_POINTS.keys()))

score = age_points(age) + MOTOR_POINTS[motor] + PUPIL_POINTS[pupils]
p_death = probability(score, *MORTALITY)
p_unfav = probability(score, *UNFAVORABLE)

st.subheader("Predicted 6-month outcome")
col1, col2 = st.columns(2)
col1.metric("Mortality", f"{p_death:.0%}")
col2.metric("Unfavorable outcome", f"{p_unfav:.0%}")
st.caption(
    "Unfavorable outcome means death, vegetative state, or severe disability "
    "on the Glasgow Outcome Scale."
)

with st.expander("How the score was calculated"):
    st.write(f"Age points: {age_points(age)}")
    st.write(f"Motor score points: {MOTOR_POINTS[motor]}")
    st.write(f"Pupil points: {PUPIL_POINTS[pupils]}")
    st.write(f"**Total core score: {score}**")
    st.write(
        "Probability = 1 / (1 + e^-LP), where LP = intercept + slope × total score."
    )

with st.expander("About this model and its limits"):
    st.write(
        "The IMPACT core model was developed from 8,509 patients with moderate "
        "or severe traumatic brain injury in clinical trials and observational "
        "studies. Predictions describe groups of patients, not individuals, and "
        "may not apply to every population or care setting."
    )
