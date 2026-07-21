"""
Example script demonstrating how to use the 3gpp_rcs_model module.
"""
from rcs_model_3gpp import TargetRCS3GPP
import numpy as np

def main():
    print("--- 3GPP RCS Model Measurements ---")
    
    # Instantiate a UAV with large size using RCS Model 2
    target_name = "UAV_large"
    model_type = 2
    
    print(f"Initializing target: {target_name} (Model {model_type})")
    target = TargetRCS3GPP(target_name=target_name, rcs_model_type=model_type)
    
    # Define angles (in degrees)
    # Scenario: Signal arriving from 45 deg azimuth, scattered towards 60 deg azimuth
    theta_i, phi_i = 90.0, 45.0
    theta_s, phi_s = 90.0, 60.0
    
    print(f"Incident angles (theta, phi): ({theta_i}, {phi_i})")
    print(f"Scattered angles (theta, phi): ({theta_s}, {phi_s})")
    
    # Compute the RCS measurements and polarization matrix
    results = target.compute_rcs(theta_i, phi_i, theta_s, phi_s)
    
    print("--- Results ---")
    print(f"Deterministic RCS value (sigma_MD_dB): {results['sigma_MD_dB']:.2f} dB")
    
    print("Cross-Polarization Matrix (CPM):")
    # Formatting complex matrix for readability
    cpm = results["cpm_matrix"]
    for row in cpm:
        row_str = "  ".join([f"{val.real:+.3f}{val.imag:+.3f}j" for val in row])
        print(f"[{row_str}]")
        
    print("Magnitudes of CPM (|CPM|):")
    print(np.abs(cpm))

if __name__ == "__main__":
    main()