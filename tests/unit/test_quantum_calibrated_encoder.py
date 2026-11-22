"""
Project Q-Veritas: Calibrated Quantum Encoder Unit Tests
Verifies mathematical bounds, edge-saturation mitigation, and numerical stability.
"""

import math
import numpy as np
import pytest

from quantum.encoders.angle_encoder import (
    map_features_to_angles,
    compute_angle_sensitivity,
    compute_sensitivity_ratio,
    evaluate_saturation_profile,
)
from backend.services.quantum.pennylane_engine import QuantumEngine


def test_angle_bounds_strict_pi():
    """All generated angles must lie strictly within [-pi, pi]."""
    test_inputs = np.linspace(-100.0, 100.0, 500)
    for method in ("arctan", "arctan_calibrated", "tanh", "tanh_calibrated"):
        scales = np.full(500, 2.5)
        angles = map_features_to_angles(test_inputs, method=method, scales=scales)
        for a in angles:
            assert -math.pi <= a <= math.pi, f"Angle {a} breached boundary [-pi, pi] for method {method}"


def test_extreme_and_invalid_inputs():
    """NaN, Inf, and extreme coordinate values must not raise runtime errors."""
    extreme_inputs = [float("nan"), float("inf"), float("-inf"), 1e9, -1e9, 0.0]
    scales = [1.0] * len(extreme_inputs)

    angles = map_features_to_angles(extreme_inputs, method="arctan_calibrated", scales=scales)
    assert len(angles) == len(extreme_inputs)
    for a in angles:
        assert not math.isnan(a)
        assert not math.isinf(a)
        assert -math.pi <= a <= math.pi


def test_calibrated_encoder_sensitivity_gain():
    """
    Standardizing PCA coordinates via reference sigma_i must prevent edge saturation
    and pull extreme outlier coordinates away from the flat asymptotic boundary (|theta| > 0.90 pi).
    """
    z_extreme = np.array([-8.67, 12.28, -0.37, 4.64])
    sigmas = np.array([5.1212, 2.5841, 2.2667, 1.4090])

    profile = evaluate_saturation_profile(z_extreme, scales=sigmas)

    # Component 0 (z = -8.67): raw angle is -0.9269*pi (heavily saturated).
    # Calibrated angle is -0.6603*pi, well within the responsive dynamic range.
    raw_angle_0_norm = abs(profile["raw_angles_normalized_pi"][0])
    cal_angle_0_norm = abs(profile["calibrated_angles_normalized_pi"][0])
    assert raw_angle_0_norm > 0.90, "Raw angle should be in the extreme boundary zone > 0.90*pi"
    assert cal_angle_0_norm < 0.75, "Calibrated angle should be pulled into the active linear zone < 0.75*pi"

    # Component 1 (z = 12.28): raw angle is 0.9483*pi. Calibrated angle is 0.8680*pi.
    raw_angle_1_norm = abs(profile["raw_angles_normalized_pi"][1])
    cal_angle_1_norm = abs(profile["calibrated_angles_normalized_pi"][1])
    assert cal_angle_1_norm < raw_angle_1_norm, "Calibration must reduce saturation distance to boundary"

    # Sensitivity at z = -8.67: Calibrated sensitivity is higher than raw
    assert profile["calibrated_sensitivities"][0] > profile["raw_sensitivities"][0]


def test_calibrated_quantum_circuit_execution():
    """Circuit with calibrated angle embedding must execute and yield bounded expectations."""
    engine = QuantumEngine(device_type="default.qubit", num_layers=2, seed=42)
    latent = np.array([-8.67, 12.28, -0.37, 4.64], dtype=np.float32)
    scales = np.array([5.1212, 2.5841, 2.2667, 1.4090], dtype=np.float32)

    expvals, meta = engine.execute_circuit(
        latent,
        target_dim=4,
        method="arctan_calibrated",
        scales=scales,
    )

    assert len(expvals) == 4
    assert meta["calibrated"] is True
    assert meta["encoding_method"] == "arctan_calibrated"
    for val in expvals:
        assert -1.0 <= val <= 1.0


def test_mathematical_derivative_ratio_with_respect_to_same_variable_z():
    """
    Independently verifies the mathematical sensitivities of:
      Raw:        theta_raw(z) = 2 * arctan(z)          => d(theta_raw)/dz = 2 / (1 + z^2)
      Calibrated: theta_cal(z) = 2 * arctan(z / sigma)  => d(theta_cal)/dz = 2 * sigma / (sigma^2 + z^2)
      Ratio:      R(z) = sigma * (1 + z^2) / (sigma^2 + z^2)

    Both derivatives are evaluated strictly with respect to the SAME input coordinate z.
    Refutes the erroneous 19.7x claim resulting from omitting the chain-rule 1/sigma factor.
    """
    eps = 1e-6

    # Test coordinate 1: z = -8.67, sigma = 5.1212
    z1 = -8.67
    s1 = 5.1212
    d_raw_analytical = 2.0 / (1.0 + z1**2)
    d_cal_analytical = (2.0 * s1) / (s1**2 + z1**2)
    ratio_analytical = compute_sensitivity_ratio(z1, s1)

    # Finite difference numerical check with respect to z
    theta_raw_plus = 2.0 * math.atan(z1 + eps)
    theta_raw_minus = 2.0 * math.atan(z1 - eps)
    d_raw_numerical = (theta_raw_plus - theta_raw_minus) / (2.0 * eps)

    theta_cal_plus = 2.0 * math.atan((z1 + eps) / s1)
    theta_cal_minus = 2.0 * math.atan((z1 - eps) / s1)
    d_cal_numerical = (theta_cal_plus - theta_cal_minus) / (2.0 * eps)

    assert d_raw_analytical == pytest.approx(d_raw_numerical, rel=1e-5)
    assert d_cal_analytical == pytest.approx(d_cal_numerical, rel=1e-5)
    assert ratio_analytical == pytest.approx(d_cal_numerical / d_raw_numerical, rel=1e-4)

    # Exact ratio check at z = -8.67: exactly 3.848x, NOT 19.7x!
    assert ratio_analytical == pytest.approx(3.848, rel=1e-2)
    assert ratio_analytical < 5.0, "Claimed 19.7x is mathematically false under same-variable calculus"

    # Test coordinate 2: z = 12.28, sigma = 2.5841
    z2 = 12.28
    s2 = 2.5841
    ratio_2 = compute_sensitivity_ratio(z2, s2)
    assert ratio_2 == pytest.approx(2.491, rel=1e-2)


def test_reproducibility_bitwise_identical():
    """Calibrated angles must be bitwise deterministic across separate invocations."""
    latent = np.array([1.2345, -2.3456, 3.4567, -4.5678])
    scales = np.array([1.0, 2.0, 3.0, 4.0])

    run1 = map_features_to_angles(latent, method="arctan_calibrated", scales=scales)
    run2 = map_features_to_angles(latent, method="arctan_calibrated", scales=scales)

    assert run1 == run2, "Angle encoding must be 100% deterministic"
