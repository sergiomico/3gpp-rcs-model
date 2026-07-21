"""
Fixed parameters for the 3GPP TR 38.901 RCS model.
"""
from dataclasses import dataclass
from typing import Tuple, List, Dict, Optional

@dataclass
class ScatteringPoint:
    name: str
    loc: Tuple[float, float, float]  # (x, y, z) offset from target center (0,0,0)
    phi_center: float
    phi_3db: float
    theta_center: float
    theta_3db: float
    g_max: float
    sigma_max: float
    theta_range: Tuple[float, float]
    phi_range: Tuple[float, float]
    sigma_h_rule: Optional[str] = None  # Rules: "theta_0_45_135_180", "theta_0_30", "always_for_roof"

@dataclass
class XPRParams:
    mu_xpr: float
    sigma_xpr: float

# Dimensions L, W, H
VEHICLE_DIMS = (5.0, 2.0, 1.6)
AGV_DIMS = (1.0, 0.6, 0.8)

def _get_sp_locs(L: float, W: float, H: float) -> Dict[str, Tuple[float, float, float]]:
    return {
        "Front": (L/2, 0, H/2),
        "Left": (0, W/2, H/2),
        "Right": (0, -W/2, H/2),
        "Back": (-L/2, 0, H/2),
        "Roof": (0, 0, H)
    }

V_LOCS = _get_sp_locs(*VEHICLE_DIMS)
A_LOCS = _get_sp_locs(*AGV_DIMS)
ORIGIN = (0.0, 0.0, 0.0)

# Table 7.9.2.1-1: Parameters on RCS for the STs with angular independent monostatic RCS values
MODEL_1_PARAMS = {
    "UAV_small": {"sigma_m_db": -12.81, "sigma_s_db": 3.74},
    "Human_model_1": {"sigma_m_db": -1.37, "sigma_s_db": 3.94}
}

# Table 7.9.2.1-2: Parameters on RCS for UAV with large size
UAV_LARGE_SPS = [
    ScatteringPoint("Left", ORIGIN, 90, 7.13, 90, 8.68, 7.43, 14.30, (45, 135), (45, 135), "theta_0_45_135_180"),
    ScatteringPoint("Back", ORIGIN, 180, 10.09, 90, 11.43, 3.99, 10.86, (45, 135), (135, 225), "theta_0_45_135_180"),
    ScatteringPoint("Right", ORIGIN, 270, 7.13, 90, 8.68, 7.43, 14.30, (45, 135), (225, 315), "theta_0_45_135_180"),
    ScatteringPoint("Front", ORIGIN, 0, 14.19, 90, 16.53, 1.02, 7.89, (45, 135), (-45, 45), "theta_0_45_135_180"),
    ScatteringPoint("Bottom", ORIGIN, 0, 0, 180, 4.93, 13.55, 20.42, (135, 180), (0, 360), "theta_0_45_135_180"),
    ScatteringPoint("Roof", ORIGIN, 0, 0, 0, 4.93, 13.55, 20.42, (0, 45), (0, 360), "theta_0_45_135_180")
]

# Table 7.9.2.1-3: Parameters on RCS for human with RCS model 2
HUMAN_MODEL_2_SPS = [
    ScatteringPoint("Front", ORIGIN, 0, 216.65, 90, 55.7, 2.14, 7.7, (0, 180), (-90, 90)),
    ScatteringPoint("Back", ORIGIN, 180, 216.65, 90, 55.7, 2.14, 7.7, (0, 180), (90, 270))
]

# Table 7.9.2.1-4: Parameters on RCS for vehicle with single scattering point
VEHICLE_SINGLE_SPS = [
    ScatteringPoint("Left", ORIGIN, 90, 26.90, 79.70, 44.42, 20.75, 13.68, (30, 180), (45, 135), "theta_0_30"),
    ScatteringPoint("Back", ORIGIN, 180, 36.32, 79.65, 36.73, 14.56, 7.50, (30, 180), (135, 225), "theta_0_30"),
    ScatteringPoint("Right", ORIGIN, 270, 26.90, 79.70, 44.42, 20.75, 13.68, (30, 180), (225, 315), "theta_0_30"),
    ScatteringPoint("Front", ORIGIN, 0, 40.54, 71.75, 29.13, 15.52, 8.45, (30, 180), (-45, 45), "theta_0_30"),
    ScatteringPoint("Roof", ORIGIN, 0, 0, 0.00, 18.13, 21.26, 14.19, (0, 30), (0, 360), "theta_0_30")
]

# Table 7.9.2.1-5: Parameters on RCS for vehicle with multiple scattering points
VEHICLE_MULTIPLE_SPS = [
    ScatteringPoint("Left", V_LOCS["Left"], 90, 26.90, 79.70, 44.42, 20.60, 20.52, (0, 180), (0, 360)),
    ScatteringPoint("Back", V_LOCS["Back"], 180, 36.32, 79.65, 36.73, 13.90, 13.82, (0, 180), (0, 360)),
    ScatteringPoint("Right", V_LOCS["Right"], 270, 26.90, 79.70, 44.42, 20.60, 20.52, (0, 180), (0, 360)),
    ScatteringPoint("Front", V_LOCS["Front"], 0, 40.54, 71.75, 29.13, 14.99, 14.91, (0, 180), (0, 360)),
    ScatteringPoint("Roof", V_LOCS["Roof"], 0, 0, 0.00, 18.13, 21.12, 21.05, (0, 180), (0, 360), "always_for_roof")
]

# Table 7.9.2.1-6: Parameters on RCS for AGV with single scattering point
AGV_SINGLE_SPS = [
    ScatteringPoint("Front", ORIGIN, 0, 13.68, 90, 13.68, 13.02, 23.29, (30, 180), (-45, 45), "theta_0_30"),
    ScatteringPoint("Left", ORIGIN, 90, 15.53, 75, 20.03, 7.33, 17.60, (30, 180), (45, 135), "theta_0_30"),
    ScatteringPoint("Back", ORIGIN, 180, 12.49, 90, 11.89, 11.01, 21.28, (30, 180), (135, 225), "theta_0_30"),
    ScatteringPoint("Right", ORIGIN, 270, 15.53, 75, 20.03, 7.33, 17.60, (30, 180), (225, 315), "theta_0_30"),
    ScatteringPoint("Roof", ORIGIN, 0, 0, 0, 11.44, 11.79, 22.06, (0, 30), (0, 360), "theta_0_30")
]

# Table 7.9.2.1-7: Parameters on RCS for AGV with multiple scattering points
AGV_MULTIPLE_SPS = [
    ScatteringPoint("Front", A_LOCS["Front"], 0, 13.68, 90, 13.68, 13.00, 30.26, (0, 180), (0, 360)),
    ScatteringPoint("Left", A_LOCS["Left"], 90, 15.53, 75, 20.03, 7.27, 24.53, (0, 180), (0, 360)),
    ScatteringPoint("Back", A_LOCS["Back"], 180, 12.49, 90, 11.89, 10.98, 28.24, (0, 180), (0, 360)),
    ScatteringPoint("Right", A_LOCS["Right"], 270, 15.53, 75, 20.03, 7.27, 24.53, (0, 180), (0, 360)),
    ScatteringPoint("Roof", A_LOCS["Roof"], 0, 0, 0, 11.44, 11.77, 29.03, (0, 180), (0, 360), "always_for_roof")
]

MODEL_2_PARAMS = {
    "UAV_large": {"k1": 6.05, "k2": 1.33, "sigma_m_db": -5.85, "sigma_s_db": 2.50, "sp": UAV_LARGE_SPS},
    "Human_model_2": {"k1": 0.5714, "k2": 0.1, "sigma_m_db": -1.37, "sigma_s_db": 3.94, "sp": HUMAN_MODEL_2_SPS},
    "Vehicle_single": {"k1": 6, "k2": 1.65, "sigma_m_db": 11.25, "sigma_s_db": 3.41, "sp": VEHICLE_SINGLE_SPS},
    "Vehicle_multiple": {"k1": 6, "k2": 1.65, "sigma_m_db": 11.25, "sigma_s_db": 3.41, "sp": VEHICLE_MULTIPLE_SPS},
    "AGV_single": {"k1": 12, "k2": 1.45, "sigma_m_db": -4.25, "sigma_s_db": 2.51, "sp": AGV_SINGLE_SPS},
    "AGV_multiple": {"k1": 12, "k2": 1.45, "sigma_m_db": -4.25, "sigma_s_db": 2.51, "sp": AGV_MULTIPLE_SPS}
}

XPR_PARAMS = {
    "UAV_small": XPRParams(13.75, 7.07),
    "UAV_large": XPRParams(13.75, 7.07),
    "Human_model_1": XPRParams(19.81, 4.25),
    "Human_model_2": XPRParams(19.81, 4.25),
    "Vehicle_single": XPRParams(21.12, 6.88),
    "Vehicle_multiple": XPRParams(21.12, 6.88),
    "AGV_single": XPRParams(9.60, 6.85),
    "AGV_multiple": XPRParams(9.60, 6.85)
}