# a package for my functions

import numpy as np
from scipy.ndimage import gaussian_filter1d

def gaussian(x, center, amplitude, fwhm):
    """ 
    Gaussian function with FWHM as input
    
    Parameters
    ----------
    - (array) | x: input values
    - (float) | center: center of the peak
    - (float) | amplitude: amplitude of the peak
    - (float) | fwhm: full width at half maximum of the peak

    Returns
    -------
    - (array) | y: output values
    """
    gamma = fwhm/2
    sigma = gamma / (np.sqrt(2*np.log(2)))
    y = amplitude * np.exp(-(x-center)**2 / (2*sigma**2))
    return y

def DHO(x, x0, amplitude, gamma):
    """
    the function of DHO profile with peak value A, 

    Keyword arguements:
    -----------------------------------------
    - (array) | x: the input x in meV
    - (float) | x0: the undamped center of the profile
    - (float) | amplitude: the peak value of the profile
    - (float) | gamma: damping term

    return:
    - (array) | y: return DHO(x)
    """
    nominator = x
    denominator = (x**2 - x0**2)**2 + (x*gamma)**2
    prefactor = amplitude*gamma**2*x0
    # prefactor = amplitude * gamma 
    y = nominator/denominator * prefactor
    bose_factor = 1/(np.exp(x/0.0013)-1)
    cut_off = 10
    bose_factor = np.where(bose_factor<cut_off, bose_factor, cut_off)
    bose_factor = np.where(bose_factor>-cut_off, bose_factor, -cut_off)
    y = y * (bose_factor+1)
    return y

def DHO_broad(x, x0, amplitude, gamma):
    """
    the broadened function of DHO profile with peak value A, undamped center at x0. The broadening is due to the finite resolution of the instrument

    Keyword arguements:
    -----------------------------------------
    - (array) | x: the input x (energy in eV)
    - (float) | x0: the undamped center of the profile
    - (float) | amplitude: the peak value of the profile
    - (float) | gamma: damping term

    return:
    - (array) | y: return DHO(x) convolved with Gaussian resolution (FWHM = 0.0395 eV)
    """ 
    resolution = 0.0395  # FWHM in eV (39.5 meV)
    sigma = resolution/(2*np.sqrt(2*np.log(2)))
    sigma_in_pixel = sigma/abs(x[1]-x[0])  # Use abs() to handle decreasing energy arrays
    y = DHO(x, x0, amplitude, gamma)
    y_filtered = gaussian_filter1d(y, sigma=sigma_in_pixel)
    return y_filtered

def poly2(x, peak_center, peak_amplitude):
    """
    the function of quadratic profile with peak value `peak_amplitude`, centered at `peak_center`, reaching 0 at x=0 and x=2*peak_center

    Keyword arguements:
    -----------------------------------------
    - (array) | x: the input x
    - (float) | peak_center: the center of the profile
    - (float) | peak_amplitude: the peak value of the profile

    return:
    - (array) | y: 2-order polynomial of x
    """
    y=x
    temp = np.where(y<=0, 0 , -(peak_amplitude/peak_center**2)*(x-peak_center)**2 + peak_amplitude)
    return temp
