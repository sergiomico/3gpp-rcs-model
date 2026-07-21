"""
Core logic for calculating the 3GPP RCS measurements and Cross-Polarization Matrix.
"""
import numpy as np
from typing import Dict, Tuple, Optional
from .parameters import MODEL_1_PARAMS, MODEL_2_PARAMS, XPR_PARAMS, ScatteringPoint

class TargetRCS3GPP:
    def __init__(self, target_name: str, rcs_model_type: int):
        """
        Initializes the target physical and scattering parameters.
        
        Args:
            target_name (str): The name of the target (e.g., 'UAV_large').
            rcs_model_type (int): The 3GPP RCS model to use (1 or 2).
        """
        self.target_name = target_name
        self.rcs_model_type = rcs_model_type
        
        # Cross-polarization parameters
        self.xpr_params = XPR_PARAMS.get(target_name)
        if not self.xpr_params:
            raise ValueError(f"XPR parameters for target '{target_name}' not found.")

        # Model-specific parameters
        if self.rcs_model_type == 1:
            params = MODEL_1_PARAMS.get(target_name)
            if not params:
                raise ValueError(f"Model 1 parameters for '{target_name}' not found.")
            self.sigma_m_db = params["sigma_m_db"]
            self.sigma_s_db = params["sigma_s_db"]
            
        elif self.rcs_model_type == 2:
            params = MODEL_2_PARAMS.get(target_name)
            if not params:
                raise ValueError(f"Model 2 parameters for '{target_name}' not found.")
            self.k1 = params["k1"]
            self.k2 = params["k2"]
            self.sigma_m_db = params["sigma_m_db"]
            self.sigma_s_db = params["sigma_s_db"]
            self.scattering_points = params["sp"]
        else:
            raise ValueError("RCS model type must be 1 or 2.")

    def _calculate_bistatic_angle(self, theta_i: float, phi_i: float, theta_s: float, phi_s: float) -> float:
        """Calculates the bistatic angle beta in degrees."""
        # Convert to radians for calculation
        th_i, ph_i = np.radians(theta_i), np.radians(phi_i)
        th_s, ph_s = np.radians(theta_s), np.radians(phi_s)
        
        cos_beta = (np.sin(th_i) * np.sin(th_s) * np.cos(ph_i - ph_s) + 
                    np.cos(th_i) * np.cos(th_s))
        # Clip to prevent floating point errors
        cos_beta = np.clip(cos_beta, -1.0, 1.0)
        return np.degrees(np.arccos(cos_beta))

    def _calculate_bisector(self, theta_i: float, phi_i: float, theta_s: float, phi_s: float) -> Tuple[float, float]:
        """Calculates the bisector angles (theta, phi) in degrees."""
        # Standard spherical to Cartesian conversion and bisector vector calculation
        th_i, ph_i = np.radians(theta_i), np.radians(phi_i)
        th_s, ph_s = np.radians(theta_s), np.radians(phi_s)
        
        v_i = np.array([np.sin(th_i)*np.cos(ph_i), np.sin(th_i)*np.sin(ph_i), np.cos(th_i)])
        v_s = np.array([np.sin(th_s)*np.cos(ph_s), np.sin(th_s)*np.sin(ph_s), np.cos(th_s)])
        
        v_bis = (v_i + v_s)
        norm = np.linalg.norm(v_bis)
        if norm < 1e-9:
            return 0.0, 0.0 # Edge case for exact opposite directions
            
        v_bis = v_bis / norm
        theta_bis = np.degrees(np.arccos(v_bis[2]))
        phi_bis = np.degrees(np.arctan2(v_bis[1], v_bis[0]))
        
        # Normalize phi to [0, 360) to match table ranges
        phi_bis = phi_bis % 360
        return theta_bis, phi_bis

    def _get_active_scattering_point(self, theta_bisector: float, phi_bisector: float) -> Optional[ScatteringPoint]:
        """Finds the active Scattering Point (SPST) based on bisector angles."""
        for sp in self.scattering_points:
            t_min, t_max = sp.theta_range
            p_min, p_max = sp.phi_range
            
            # Handle wrap-around for phi if necessary (e.g., [-45, 45])
            p_bis_wrapped = phi_bisector
            if p_min < 0 and phi_bisector > 180:
                p_bis_wrapped -= 360
                
            if (t_min <= theta_bisector <= t_max) and (p_min <= p_bis_wrapped <= p_max):
                return sp
        return None

    def _compute_cpm(self) -> np.ndarray:
        """Computes the 2x2 Cross-Polarization Matrix (CPM) with random phases and amplitudes."""
        # 1. Generate XPR sample from log-normal distribution
        xpr_db = np.random.normal(loc=self.xpr_params.mu_xpr, scale=self.xpr_params.sigma_xpr)
        kappa = 10 ** (xpr_db / 10) # Convert dB to linear
        
        # 2. Generate random phases uniformly in (-pi, pi)
        phases = np.random.uniform(-np.pi, np.pi, size=(2, 2))
        
        # 3. Assemble the CPM matrix (Eq. 7.9.2-5)
        cpm = np.zeros((2, 2), dtype=complex)
        cpm[0, 0] = np.exp(1j * phases[0, 0])
        cpm[0, 1] = np.sqrt(1 / kappa) * np.exp(1j * phases[0, 1])
        cpm[1, 0] = np.sqrt(1 / kappa) * np.exp(1j * phases[1, 0])
        cpm[1, 1] = np.exp(1j * phases[1, 1])
        
        return cpm

    def compute_rcs(self, theta_i: float, phi_i: float, theta_s: float, phi_s: float) -> Dict[str, np.ndarray]:
        """
        Calculates the RCS measurements and the polarization matrix.
        
        Args:
            theta_i, phi_i: Incident angles (degrees).
            theta_s, phi_s: Scattered angles (degrees).
            
        Returns:
            dict: Containing the 'sigma_MD_dB' scalar and 'cpm_matrix' 2x2 numpy array.
        """
        beta = self._calculate_bistatic_angle(theta_i, phi_i, theta_s, phi_s)
        sigma_md_db = -np.inf # Default to -inf (effect of forward scattering)
        
        # NOTE: Forward scattering effect is set to -inf when beta is exactly 180
        if np.isclose(beta, 180.0):
            pass # sigma_md_db remains -inf
            
        elif self.rcs_model_type == 1:
            # Equation 7.9.2-2
            sigma_md_db = self.sigma_m_db - 3 * np.sin(np.radians(beta / 2))
            
        elif self.rcs_model_type == 2:
            theta_bis, phi_bis = self._calculate_bisector(theta_i, phi_i, theta_s, phi_s)
            sp = self._get_active_scattering_point(theta_bis, phi_bis)
            
            if sp:
                # Calculate angular attenuations
                sigma_v_db = 0.0
                if sp.theta_3db > 0:
                    sigma_v_db = -min(12 * ((theta_bis - sp.theta_center) / sp.theta_3db)**2, sp.sigma_max)
                    
                sigma_h_db = 0.0
                # Handle special NOTE rules: When theta is in [0,45] or [135,180], sigma_H_db = 0
                if not ((0 <= theta_bis <= 45) or (135 <= theta_bis <= 180)) and sp.phi_3db > 0:
                    phi_diff = phi_bis - sp.phi_center
                    # Handle circular shortest path
                    phi_diff = (phi_diff + 180) % 360 - 180
                    sigma_h_db = -min(12 * (phi_diff / sp.phi_3db)**2, sp.sigma_max)
                
                # Equation 7.9.2-3
                term1 = sp.g_max - min(-(sigma_v_db + sigma_h_db), sp.sigma_max)
                term2 = self.k1 * np.sin(self.k2 * np.radians(beta) / 2)
                term3 = 5 * np.log10(np.cos(np.radians(beta) / 2) + 1e-12) # Avoid log(0)
                
                val_1 = term1 - term2 + term3
                val_2 = sp.g_max - sp.sigma_max
                
                sigma_md_db = max(val_1, val_2)

        cpm_matrix = self._compute_cpm()

        return {
            "sigma_MD_dB": sigma_md_db,
            "cpm_matrix": cpm_matrix
        }