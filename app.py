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

# ---------------------------------------------------------------
# Metallic + pastel styling (optional; delete this block to remove it)
# ---------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Pearl background with a soft silver sheen */
    .stApp {
        background: linear-gradient(135deg, #F7F6F9 0%, #ECEBF0 45%, #F6EEF3 100%);
    }
    /* Title in a silver-to-lavender metallic gradient */
    h1 {
        background: linear-gradient(90deg, #6E6A78, #9C83C4, #C49BB4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    /* Result cards: brushed-metal look with pastel tints */
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #FFFFFF 0%, #E4E2EA 50%, #F3E8EE 100%);
        border: 1px solid #D6D3DD;
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow: 0 2px 6px rgba(110, 106, 120, 0.15);
    }
    /* Expandable sections in soft mint-silver */
    [data-testid="stExpander"] {
        background: linear-gradient(145deg, #F2F7F4, #ECEBF0);
        border: 1px solid #D6D3DD;
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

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
