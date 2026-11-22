"""
Project Q-Veritas: Quantum Feature Encoders & Calibration Engine
Encodes continuous classical PCA latent coordinates into continuous Hilbert space rotation angles.
Addresses and mitigates arctan edge saturation via component-standardized manifold scaling.
"""

import math
from typing import List, Union, Optional, Dict, Any
import numpy as np
import torch


def compute_angle_sensitivity(z: float, scale: float = 1.0) -> float:
    """
    Computes local encoder gradient sensitivity d(theta)/dz for calibrated arctan
    with respect to the SAME original input coordinate z:
    
    theta_cal(z) = 2 * arctan(z / sigma)
    By chain rule:
      d(theta_cal)/dz = 2 / (1 + (z / sigma)^2) * (1 / sigma)
                      = 2 * sigma / (sigma^2 + z^2)
    
    Sensitivity Ratio R(z) vs raw theta_raw(z) = 2 * arctan(z):
      d(theta_raw)/dz = 2 / (1 + z^2)
      R(z) = [d(theta_cal)/dz] / [d(theta_raw)/dz]
           = [sigma * (1 + z^2)] / [sigma^2 + z^2]
    
    Note on previous literature / audit findings:
      Comparing d(theta)/d(z_tilde) (where z_tilde = z / sigma) directly against
      d(theta_raw)/dz yields an inflated 19.7x factor due to omitting the (1/sigma)
      chain-rule derivative term. Evaluated rigorously against the identical raw
      variable z, the true sensitivity gain at z = -8.67 (sigma = 5.1212) is 3.848x,
      and at z = 12.28 (sigma = 2.5841) is 2.491x.
    """
    s = max(float(scale), 1e-6)
    z_val = float(z)
    return (2.0 * s) / (s**2 + z_val**2)


def compute_sensitivity_ratio(z: float, scale: float = 1.0) -> float:
    """
    Computes the exact sensitivity ratio R(z) = (d theta_cal / dz) / (d theta_raw / dz)
    evaluated with respect to the SAME input coordinate z.
    """
    s = max(float(scale), 1e-6)
    z_val = float(z)
    d_raw = 2.0 / (1.0 + z_val**2)
    d_cal = (2.0 * s) / (s**2 + z_val**2)
    return d_cal / max(d_raw, 1e-12)


def map_features_to_angles(
    features: Union[torch.Tensor, np.ndarray, List[float]],
    method: str = "arctan",
    scales: Optional[Union[np.ndarray, List[float]]] = None,
) -> List[float]:
    """
    Transforms continuous classical features into quantum rotation angles theta in [-pi, pi].

    Methods:
    - 'arctan': Raw mapping theta_i = 2.0 * arctan(z_i). Baseline, subject to saturation for |z| > 5.
    - 'arctan_calibrated': Standardized mapping theta_i = 2.0 * arctan(z_i / sigma_i), where sigma_i
      is the reference standard deviation of principal component i. Prevents boundary clustering.
    - 'tanh': Sigmoidal bounded mapping theta_i = pi * tanh(z_i).
    - 'tanh_calibrated': Standardized sigmoidal mapping theta_i = pi * tanh(z_i / sigma_i).

    Args:
        features: 1D or [1, d] latent representation
        method: Chosen encoding scheme
        scales: Component standard deviations [d] from reference PCA variance (sigma_i = sqrt(lambda_i))

    Returns:
        List of continuous rotation angles [d] bounded strictly in [-pi, pi].
    """
    if isinstance(features, torch.Tensor):
        vals = features.detach().cpu().squeeze().tolist()
    elif isinstance(features, np.ndarray):
        vals = features.squeeze().tolist()
    else:
        vals = list(features)

    if not isinstance(vals, list):
        vals = [vals]

    scale_vals: Optional[List[float]] = None
    if scales is not None:
        if isinstance(scales, (torch.Tensor, np.ndarray)):
            scale_vals = [float(s) for s in scales.squeeze().tolist()]
        else:
            scale_vals = [float(s) for s in scales]

    angles: List[float] = []

    for i, x in enumerate(vals):
        val = float(x)
        # Numerical guard: protect against NaN / Inf inputs
        if math.isnan(val) or math.isinf(val):
            val = math.copysign(10.0, val) if math.isinf(val) else 0.0

        scale = scale_vals[i] if (scale_vals is not None and i < len(scale_vals) and scale_vals[i] > 1e-6) else 1.0

        if method in ("arctan_calibrated", "calibrated"):
            # Standardized arctan mapping
            z_scaled = val / scale
            theta = 2.0 * math.atan(z_scaled)
        elif method == "tanh_calibrated":
            z_scaled = val / scale
            theta = math.pi * math.tanh(z_scaled)
        elif method == "tanh":
            theta = math.pi * math.tanh(val)
        else:
            # Baseline raw arctan
            theta = 2.0 * math.atan(val)

        # Clamping guard: ensure angle lies strictly in [-pi, pi]
        theta_clamped = max(-math.pi, min(math.pi, theta))
        rounded = round(theta_clamped, 6)
        if rounded > math.pi:
            rounded = float(math.pi)
        elif rounded < -math.pi:
            rounded = float(-math.pi)
        angles.append(rounded)

    return angles


def evaluate_saturation_profile(
    coordinates: Union[np.ndarray, List[float]],
    scales: Optional[Union[np.ndarray, List[float]]] = None,
) -> Dict[str, Any]:
    """
    Compares raw vs calibrated angle distributions and gradient sensitivities
    for an empirical coordinate vector.
    """
    raw_angles = map_features_to_angles(coordinates, method="arctan")
    cal_angles = map_features_to_angles(coordinates, method="arctan_calibrated", scales=scales)

    coords_list = [float(c) for c in (coordinates.tolist() if isinstance(coordinates, np.ndarray) else coordinates)]
    scale_list = [float(s) for s in (scales.tolist() if isinstance(scales, np.ndarray) else (scales or [1.0]*len(coords_list)))]

    raw_sensitivities = [2.0 / (1.0 + c**2) for c in coords_list]
    cal_sensitivities = [compute_angle_sensitivity(c, s) for c, s in zip(coords_list, scale_list)]
    sensitivity_ratios = [
        compute_sensitivity_ratio(c, s) for c, s in zip(coords_list, scale_list)
    ]

    return {
        "raw_coordinates": coords_list,
        "component_scales": scale_list,
        "raw_angles_rad": raw_angles,
        "calibrated_angles_rad": cal_angles,
        "raw_angles_normalized_pi": [round(a / math.pi, 4) for a in raw_angles],
        "calibrated_angles_normalized_pi": [round(a / math.pi, 4) for a in cal_angles],
        "raw_sensitivities": [round(s, 5) for s in raw_sensitivities],
        "calibrated_sensitivities": [round(s, 5) for s in cal_sensitivities],
        "sensitivity_ratios": [round(r, 4) for r in sensitivity_ratios],
        "mean_raw_sensitivity": round(float(np.mean(raw_sensitivities)), 5),
        "mean_calibrated_sensitivity": round(float(np.mean(cal_sensitivities)), 5),
    }
