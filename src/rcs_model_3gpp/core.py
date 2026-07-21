"""
Core logic for calculating the 3GPP RCS measurements and Cross-Polarization Matrix (CIR).
"""
import numpy as np
from typing import List, Tuple, Dict, Any
from .parameters import MODEL_1_PARAMS, MODEL_2_PARAMS, XPR_PARAMS, ScatteringPoint

C_LIGHT = 299792458.0  # m/s

class TargetRCS3GPP:
    def __init__(self, target_name: str, rcs_model_type: int):
        self.target_name = target_name
        self.rcs_model_type = rcs_model_type
        
        self.xpr_params = XPR_PARAMS.get(target_name)
        if not self.xpr_params:
            raise ValueError(f"XPR parameters for target '{target_name}' not found.")

        if self.rcs_model_type == 1:
            params = MODEL_1_PARAMS.get(target_name)
            if not params:
                raise ValueError(f"Model 1 parameters for '{target_name}' not found.")
            self.sigma_m_db = params["sigma_m_db"]
            self.sigma_s_db = params["sigma_s_db"]
            self.scattering_points = []
            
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

    def _cart_to_spherical(self, vec: np.ndarray) -> Tuple[float, float, float]:
        """Converts Cartesian vector to spherical (r, theta_deg, phi_deg)."""
        r = np.linalg.norm(vec)
        if r < 1e-9:
            return 0.0, 0.0, 0.0
        theta = np.degrees(np.arccos(np.clip(vec[2] / r, -1.0, 1.0)))
        phi = np.degrees(np.arctan2(vec[1], vec[0])) % 360
        return r, theta, phi

    def _calculate_bisector(self, vec_i: np.ndarray, vec_s: np.ndarray) -> Tuple[float, float, float]:
        """Calculates bisector angles and bistatic angle beta."""
        v_i_norm = vec_i / np.linalg.norm(vec_i)
        v_s_norm = vec_s / np.linalg.norm(vec_s)
        
        cos_beta = np.clip(np.dot(v_i_norm, v_s_norm), -1.0, 1.0)
        beta = np.degrees(np.arccos(cos_beta))
        
        v_bis = v_i_norm + v_s_norm
        norm_bis = np.linalg.norm(v_bis)
        if norm_bis < 1e-9:
            return beta, 0.0, 0.0
            
        v_bis = v_bis / norm_bis
        theta_bis = np.degrees(np.arccos(np.clip(v_bis[2], -1.0, 1.0)))
        phi_bis = np.degrees(np.arctan2(v_bis[1], v_bis[0])) % 360
        return beta, theta_bis, phi_bis

    def _is_sp_active(self, sp: ScatteringPoint, theta_bis: float, phi_bis: float) -> bool:
        t_min, t_max = sp.theta_range
        p_min, p_max = sp.phi_range
        
        p_bis_wrapped = phi_bis
        if p_min < 0 and phi_bis > 180:
            p_bis_wrapped -= 360
            
        return (t_min <= theta_bis <= t_max) and (p_min <= p_bis_wrapped <= p_max)

    def _apply_sigma_h_rule(self, sp: ScatteringPoint, theta_bis: float) -> bool:
        """Returns True if sigma_H_dB should be forced to 0 based on the target's NOTE."""
        rule = sp.sigma_h_rule
        if rule == "theta_0_45_135_180":
            return (0 <= theta_bis <= 45) or (135 <= theta_bis <= 180)
        elif rule == "theta_0_30":
            return (0 <= theta_bis < 30)
        elif rule == "always_for_roof":
            return True
        return False

    def _compute_cpm(self) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Computes the CPM and returns it alongside its stochastic parameters."""
        xpr_db = np.random.normal(loc=self.xpr_params.mu_xpr, scale=self.xpr_params.sigma_xpr)
        kappa = 10 ** (xpr_db / 10)
        phases = np.random.uniform(-np.pi, np.pi, size=(2, 2))
        
        cpm = np.zeros((2, 2), dtype=complex)
        cpm[0, 0] = np.exp(1j * phases[0, 0])
        cpm[0, 1] = np.sqrt(1 / kappa) * np.exp(1j * phases[0, 1])
        cpm[1, 0] = np.sqrt(1 / kappa) * np.exp(1j * phases[1, 0])
        cpm[1, 1] = np.exp(1j * phases[1, 1])
        
        stochastic_data = {
            "xpr_db": xpr_db,
            "kappa_linear": kappa,
            "phases_rad": phases
        }
        return cpm, stochastic_data

    def _compute_sigma_s_linear(self, sigma_s_db_param: float) -> Tuple[float, Dict[str, Any]]:
        """Calculates sigma_S and returns it alongside its stochastic parameters."""
        mu_sigma_s_db = (-np.log(10) / 20) * (sigma_s_db_param ** 2)
        s_db_rand = np.random.normal(loc=mu_sigma_s_db, scale=sigma_s_db_param)
        sigma_s_linear = 10 ** (s_db_rand / 10)
        
        stochastic_data = {
            "mu_sigma_s_db": mu_sigma_s_db,
            "s_db_rand": s_db_rand
        }
        return sigma_s_linear, stochastic_data

    def compute_rcs_results(self, stx_pos: np.ndarray, srx_pos: np.ndarray) -> List[Dict[str, Any]]:
        """
        Calculates detailed RCS measurements for each valid Scattering Point.
        
        Args:
            stx_pos: Sensing transmitter Cartesian coordinates (x, y, z) in meters.
            srx_pos: Sensing receiver Cartesian coordinates (x, y, z) in meters.
            
        Returns:
            List[Dict]: A list of dictionaries containing the parameters, CPM, 
                        and stochastic data for each active SP.
        """
        sp_results = []
        
        if self.rcs_model_type == 1:
            d_i, _, _ = self._cart_to_spherical(stx_pos)
            d_s, _, _ = self._cart_to_spherical(srx_pos)
            beta, _, _ = self._calculate_bisector(stx_pos, srx_pos)
            
            sigma_m_linear = 10 ** (self.sigma_m_db / 10)
            sigma_md_db = 10 * np.log10(sigma_m_linear) - 3 * np.sin(np.radians(beta / 2))
            
            sigma_s_linear, s_stochastic = self._compute_sigma_s_linear(self.sigma_s_db)
            sigma_rcs_linear = (10 ** (sigma_md_db / 10)) * sigma_s_linear
            
            cpm, cpm_stochastic = self._compute_cpm()
            tof_ns = ((d_i + d_s) / C_LIGHT) * 1e9
            
            sp_results.append({
                "sp_name": "TargetCenter",
                "sigma_md_db": sigma_md_db,
                "sigma_s_linear": sigma_s_linear,
                "sigma_rcs_linear": sigma_rcs_linear,
                "tof_ns": tof_ns,
                "cpm_matrix": cpm,
                "stochastic_params": {
                    "sigma_s": s_stochastic,
                    "cpm": cpm_stochastic
                }
            })
            
        elif self.rcs_model_type == 2:
            for sp in self.scattering_points:
                sp_loc = np.array(sp.loc)
                vec_i = stx_pos - sp_loc
                vec_s = srx_pos - sp_loc
                
                d_i = np.linalg.norm(vec_i)
                d_s = np.linalg.norm(vec_s)
                beta, theta_bis, phi_bis = self._calculate_bisector(vec_i, vec_s)
                
                if not self._is_sp_active(sp, theta_bis, phi_bis):
                    continue
                    
                sigma_v_db = 0.0
                if sp.theta_3db > 0:
                    sigma_v_db = -min(12 * ((theta_bis - sp.theta_center) / sp.theta_3db)**2, sp.sigma_max)
                    
                sigma_h_db = 0.0
                if not self._apply_sigma_h_rule(sp, theta_bis) and sp.phi_3db > 0:
                    phi_diff = (phi_bis - sp.phi_center + 180) % 360 - 180
                    sigma_h_db = -min(12 * (phi_diff / sp.phi_3db)**2, sp.sigma_max)
                
                term1 = sp.g_max - min(-(sigma_v_db + sigma_h_db), sp.sigma_max)
                term2 = self.k1 * np.sin(self.k2 * np.radians(beta) / 2)
                term3 = 5 * np.log10(np.cos(np.radians(beta) / 2) + 1e-12)
                
                sigma_md_db = max(term1 - term2 + term3, sp.g_max - sp.sigma_max)
                
                sigma_s_linear, s_stochastic = self._compute_sigma_s_linear(self.sigma_s_db)
                sigma_rcs_linear = (10 ** (sigma_md_db / 10)) * sigma_s_linear
                
                cpm, cpm_stochastic = self._compute_cpm()
                tof_ns = ((d_i + d_s) / C_LIGHT) * 1e9
                
                sp_results.append({
                    "sp_name": sp.name,
                    "sigma_md_db": sigma_md_db,
                    "sigma_s_linear": sigma_s_linear,
                    "sigma_rcs_linear": sigma_rcs_linear,
                    "tof_ns": tof_ns,
                    "cpm_matrix": cpm,
                    "stochastic_params": {
                        "sigma_s": s_stochastic,
                        "cpm": cpm_stochastic
                    }
                })
                
        return sp_results

    def compute_rcs(self, stx_pos: np.ndarray, srx_pos: np.ndarray, fc_hz: float) -> np.ndarray:
        """
        Calculates the final complex RCS matrix combining all active Scattering Points.
        
        Args:
            stx_pos: Sensing transmitter Cartesian coordinates (x, y, z) in meters.
            srx_pos: Sensing receiver Cartesian coordinates (x, y, z) in meters.
            fc_hz: Carrier frequency in Hz to compute the TOF phase shift.
            
        Returns:
            np.ndarray: A 2x2 complex matrix combining the coherent sum of all valid SPs.
        """
        sp_results = self.compute_rcs_results(stx_pos, srx_pos)
        total_rcs = np.zeros((2, 2), dtype=complex)
        
        for res in sp_results:
            phase_tof = -2 * np.pi * fc_hz * (res["tof_ns"] * 1e-9)
            cir_sp = np.sqrt(res["sigma_rcs_linear"]) * res["cpm_matrix"] * np.exp(1j * phase_tof)
            total_rcs += cir_sp
            
        return total_rcs