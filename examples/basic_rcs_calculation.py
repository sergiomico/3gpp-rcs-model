"""
Example script demonstrating how to use the 3gpp_rcs_model module.
"""
from rcs_model_3gpp import TargetRCS3GPP
import numpy as np

def main():
    print("--- 3GPP RCS Model Measurements ---")
    
    # Instantiate a UAV with large size using RCS Model 2
    target_name = "Vehicle_multiple"
    model_type = 2
    
    print(f"Initializing target: {target_name} (Model {model_type})")
    target = TargetRCS3GPP(target_name=target_name, rcs_model_type=model_type)
    
    # Compute the RCS measurements and polarization matrix
    stx_pos = np.array([10.0, 10.0, 0.0])
    srx_pos = np.array([10.0, 5.0, 0.0])
    compute_rcs_results = target.compute_rcs_results(stx_pos, srx_pos)
    print(compute_rcs_results)

if __name__ == "__main__":
    main()