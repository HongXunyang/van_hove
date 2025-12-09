"""
RIXS Spectrum Fitting Model

This module provides a combined model for fitting RIXS spectra:
- Gaussian function for the elastic peak (at ~0 eV)
- DHO (Damped Harmonic Oscillator) function for the magnon excitation

The model is designed to fit spectra in the energy range (-0.01, 0.45) eV.
"""

import json
import numpy as np
from scipy.optimize import curve_fit
from pathlib import Path

# Import functions from my_functions
from rixs_fit.model.my_functions import gaussian, DHO_broad, poly2


def rixs_model(x, elastic_position, elastic_intensity, elastic_fwhm,
               phonon_position, phonon_intensity, phonon_fwhm,
               magnon_x0, magnon_intensity, magnon_gamma,
               background_center, background_amplitude):
    """
    Combined RIXS model: elastic (Gaussian) + phonon (Gaussian) + magnon (DHO_broad) + background (poly2)
    
    Parameters
    ----------
    x : array
        Energy values in eV
    elastic_position : float
        Center position of the elastic peak (should be ~0 eV)
    elastic_intensity : float
        Amplitude of the elastic peak
    elastic_fwhm : float
        Full width at half maximum of the elastic peak
    phonon_position : float
        Center position of the phonon peak (0.04-0.08 eV)
    phonon_intensity : float
        Amplitude of the phonon peak
    phonon_fwhm : float
        Full width at half maximum of the phonon peak (~0.04 eV)
    magnon_x0 : float
        Undamped center frequency of the magnon (DHO)
    magnon_intensity : float
        Amplitude of the magnon peak
    magnon_gamma : float
        Damping term for the magnon (DHO)
    background_center : float
        Peak center of the background parabola (~0.4 eV)
    background_amplitude : float
        Amplitude of the background (< 0.02)
    
    Returns
    -------
    y : array
        Model intensity values
    """
    elastic = gaussian(x, elastic_position, elastic_intensity, elastic_fwhm)
    phonon = gaussian(x, phonon_position, phonon_intensity, phonon_fwhm)
    magnon = DHO_broad(x, magnon_x0, magnon_intensity, magnon_gamma)
    background = poly2(x, background_center, background_amplitude)
    return elastic + phonon + magnon + background


def fit_spectrum(energy, intensity, verbose=False):
    """
    Fit a single RIXS spectrum with the combined model.
    
    Parameters
    ----------
    energy : array
        Energy values in eV
    intensity : array
        Intensity values
    verbose : bool
        If True, print fitting progress
    
    Returns
    -------
    fit_result : dict
        Dictionary containing fitted parameters and their uncertainties
    """
    # Convert to numpy arrays
    energy = np.array(energy)
    intensity = np.array(intensity)
    
    # Mask to the fitting range (-0.01, 0.45) eV
    mask = (energy >= -0.15) & (energy <= 0.45)
    x_fit = energy[mask]
    y_fit = intensity[mask]
    
    # Sort by energy (ascending) to ensure consistent fitting
    sort_idx = np.argsort(x_fit)
    x_fit = x_fit[sort_idx]
    y_fit = y_fit[sort_idx]
    

    # Initial guesses based on actual data
    # Elastic peak: position ~0, intensity from max near 0, FWHM ~0.04 eV
    elastic_region_mask = (x_fit >= -0.1) & (x_fit <= 0.1)
    if np.any(elastic_region_mask):
        elastic_intensity_guess = np.max(y_fit[elastic_region_mask])
    else:
        elastic_intensity_guess = np.max(y_fit)
    phonon_intensity_guess = elastic_intensity_guess * 0.2
    magnon_intensity_guess = elastic_intensity_guess * 0.6
    
    # Scale factor for bounds based on data magnitude
    max_intensity = np.max(y_fit) * 2
    
    p0 = [
        0.0,                      # elastic_position
        elastic_intensity_guess,  # elastic_intensity
        0.04,                     # elastic_fwhm
        0.06,                     # phonon_position
        phonon_intensity_guess,   # phonon_intensity
        0.04,                     # phonon_fwhm
        0.2,                      # magnon_x0
        magnon_intensity_guess,   # magnon_intensity
        0.1,                      # magnon_gamma
        0.4,                      # background_center
        magnon_intensity_guess*0.1,                      # background_amplitude
    ]
    
    # Bounds for the parameters
    bounds = (
        # Lower bounds
        [-0.1, 0, 0.038, 0.04, 0, 0.03, 0.08, 0, 0.01, 0.1, 0],
        # Upper bounds
        [0.02, max_intensity, 0.042, 0.08, max_intensity, 0.05, 0.65, max_intensity, 0.5, 1.0, max_intensity*0.1]
    )
    
    try:
        popt, pcov = curve_fit(
            rixs_model, x_fit, y_fit,
            p0=p0,
            bounds=bounds,
            maxfev=10000
        )
        perr = np.sqrt(np.diag(pcov))
        success = True
    except Exception as e:
        # Print error for debugging
        print(f"    Fitting failed: {type(e).__name__}: {e}")
        popt = p0
        perr = [np.nan] * len(p0)
        success = False
    
    # Create result dictionary with user-friendly names
    fit_result = {
        "elastic_position": float(popt[0]),
        "elastic_position_uncertainty": float(perr[0]),
        "elastic_intensity": float(popt[1]),
        "elastic_intensity_uncertainty": float(perr[1]),
        "elastic_fwhm": float(popt[2]),
        "elastic_fwhm_uncertainty": float(perr[2]),
        "phonon_position": float(popt[3]),
        "phonon_position_uncertainty": float(perr[3]),
        "phonon_intensity": float(popt[4]),
        "phonon_intensity_uncertainty": float(perr[4]),
        "phonon_fwhm": float(popt[5]),
        "phonon_fwhm_uncertainty": float(perr[5]),
        "magnon_x0": float(popt[6]),
        "magnon_x0_uncertainty": float(perr[6]),
        "magnon_intensity": float(popt[7]),
        "magnon_intensity_uncertainty": float(perr[7]),
        "magnon_gamma": float(popt[8]),
        "magnon_gamma_uncertainty": float(perr[8]),
        "background_center": float(popt[9]),
        "background_center_uncertainty": float(perr[9]),
        "background_amplitude": float(popt[10]),
        "background_amplitude_uncertainty": float(perr[10]),
        "fit_success": success,
        "info": (
            "RIXS spectrum fitting model: Gaussian (elastic) + Gaussian (phonon) + DHO_broad (magnon) + poly2 (background). "
            "elastic_position: center of elastic peak in eV (should be ~0). "
            "elastic_intensity: amplitude of elastic peak. "
            "elastic_fwhm: FWHM of elastic peak in eV. "
            "phonon_position: center of phonon peak in eV (0.04-0.08). "
            "phonon_intensity: amplitude of phonon peak. "
            "phonon_fwhm: FWHM of phonon peak in eV. "
            "magnon_x0: undamped center frequency of magnon excitation in eV. "
            "magnon_intensity: amplitude of magnon peak. "
            "magnon_gamma: damping term for magnon (DHO). "
            "background_center: peak center of background parabola. "
            "background_amplitude: amplitude of background. "
            "Parameters with '_uncertainty' suffix are the fitting uncertainties (standard deviation from covariance matrix)."
        )
    }
    
    return fit_result


def fit_all_spectra(data_path, output_path, verbose=True):
    """
    Fit all spectra in the unified data file.
    
    Parameters
    ----------
    data_path : str or Path
        Path to the unified_data.json file
    output_path : str or Path
        Path to save the fit results
    verbose : bool
        If True, print progress
    """
    # Load data
    with open(data_path, 'r') as f:
        data = json.load(f)
    
    # Create output structure
    output = {"information": data["information"]}
    
    total_scans = 0
    successful_fits = 0
    
    # Iterate over all L values
    for key in data.keys():
        if key == "information":
            continue
        
        if verbose:
            print(f"\nProcessing L = {key} ({len(data[key])} scans)")
        
        output[key] = []
        
        for i, scan in enumerate(data[key]):
            total_scans += 1
            
            # Get energy and intensity
            energy = scan["energy"]
            intensity = scan["intensity"]
            
            # Fit the spectrum
            try:
                fit_result = fit_spectrum(energy, intensity, verbose=False)
                if fit_result["fit_success"]:
                    successful_fits += 1
            except Exception as e:
                if verbose:
                    print(f"  Scan {i+1}: Fitting error - {e}")
                fit_result = {
                    "elastic_position": None,
                    "elastic_position_uncertainty": None,
                    "elastic_intensity": None,
                    "elastic_intensity_uncertainty": None,
                    "elastic_fwhm": None,
                    "elastic_fwhm_uncertainty": None,
                    "phonon_position": None,
                    "phonon_position_uncertainty": None,
                    "phonon_intensity": None,
                    "phonon_intensity_uncertainty": None,
                    "phonon_fwhm": None,
                    "phonon_fwhm_uncertainty": None,
                    "magnon_x0": None,
                    "magnon_x0_uncertainty": None,
                    "magnon_intensity": None,
                    "magnon_intensity_uncertainty": None,
                    "magnon_gamma": None,
                    "magnon_gamma_uncertainty": None,
                    "background_center": None,
                    "background_center_uncertainty": None,
                    "background_amplitude": None,
                    "background_amplitude_uncertainty": None,
                    "fit_success": False,
                    "error": str(e),
                    "info": "Fitting failed for this spectrum."
                }
            
            # Create output entry with original data + fit results
            output_entry = {
                "H": scan["H"],
                "K": scan["K"],
                "L": scan["L"],
                "energy": scan["energy"],
                "intensity": scan["intensity"],
                "mirror": scan["mirror"],
                "meta_data": scan["meta_data"],
                "fit_result": fit_result
            }
            
            output[key].append(output_entry)
            
            if verbose and fit_result["fit_success"]:
                print(f"  Scan {i+1}: magnon_x0 = {fit_result['magnon_x0']:.4f} eV, "
                      f"gamma = {fit_result['magnon_gamma']:.4f}")
    
    if verbose:
        print(f"\n{'='*50}")
        print(f"Total scans: {total_scans}")
        print(f"Successful fits: {successful_fits} ({100*successful_fits/total_scans:.1f}%)")
    
    # Ensure output directory exists
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Save results
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)
    
    if verbose:
        print(f"\nResults saved to: {output_path}")
    
    return output


if __name__ == "__main__":
    # Paths
    project_root = Path(__file__).parent.parent.parent
    data_path = project_root / "data" / "raw" / "unified_data.json"
    output_path = project_root / "data" / "rixs_fit" / "fit_params.json"
    
    # Run fitting
    fit_all_spectra(data_path, output_path, verbose=True)

