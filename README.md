# 3GPP RCS Model for ISAC Channels

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A Python package implementing the 3GPP TR 38.901 Reconfigurable Intelligent Surface (RIS) and target Radar Cross Section (RCS) models for Integrated Sensing and Communications (ISAC) channels. This tool provides a simple, object-oriented approach to computing deterministic RCS values and Cross-Polarization Matrices (CPM) based on incident and scattered angles.

## Installation

This project uses [`uv`](https://docs.astral.sh/uv/) for fast and reproducible environment management.

### For Users

You can install the package directly from GitHub:

```bash
uv add git+https://github.com/sergiomico/rcs-model-3gpp.git
```

### For Developers

If you want to clone and modify the code locally:

```bash
git clone https://github.com/sergiomico/rcs-model-3gpp.git
cd rcs-model-3gpp
uv sync
```

## Quick Start

The module requires the user to instantiate a `TargetRCS3GPP` object by specifying the target type and the RCS model (1 or 2). Then, pass the incident and scattered angles to obtain the measurements.

```python
from rcs_model_3gpp import TargetRCS3GPP
import numpy as np

# Instantiate a large UAV using 3GPP RCS Model 2
target = TargetRCS3GPP(target_name="UAV_large", rcs_model_type=2)

# Define incident and scattered angles (theta, phi) in degrees
theta_i, phi_i = 90.0, 45.0
theta_s, phi_s = 90.0, 60.0

# Compute measurements
results = target.compute_rcs(theta_i, phi_i, theta_s, phi_s)

print(f"Deterministic RCS (sigma_MD_dB): {results['sigma_MD_dB']:.2f} dB")
print("Cross-Polarization Matrix (CPM):")
print(results["cpm_matrix"])
```

## Supported Targets

Currently, the model supports the configurations specified in the 3GPP TR 38.901 specifications:
* `UAV_small`
* `UAV_large`
* `Human_model_1`
* `Vehicle`
* `AGV`

## Citation

If you use this model in your academic or research work, please consider citing it.

```bibtex
@software{mico2026rcs,
  author       = {Sergio Micó-Rosa},
  title        = {3GPP RCS Model for ISAC Channels},
  year         = {2026},
  publisher    = {GitHub},
  journal      = {GitHub repository},
  howpublished = {\url{https://github.com/sergiomico/rcs-model-3gpp}}
}
```