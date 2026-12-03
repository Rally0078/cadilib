import numpy as np
from scipy.stats import describe, mode
from scipy import ndimage
from scipy.interpolate import CubicSpline
from skimage import measure
from typing import Literal
import polars as pl
import pandas as pd
from typing import TYPE_CHECKING
    

def calculate_pixbins(freqs, heights):
    pixel_counts = []
    medians = []
    freqs_flayer = []
    freq_bins = np.unique(freqs)
    prev_median = 0
    for idx, freq in enumerate(freq_bins):
        freq_idx = np.argwhere(freqs == freq)
        height_flayer_idx = np.argwhere(heights >= 160)
        filter_indices = np.intersect1d(freq_idx.flatten(), height_flayer_idx.flatten())
        heights_flayer_filtered = heights[filter_indices]
        if len(filter_indices) > 0:
            pixel_counts.append((idx, freq, filter_indices, heights_flayer_filtered))
            median = np.median(heights_flayer_filtered)
            if median > 1.5 * np.min(heights_flayer_filtered) and median > 1.25 * prev_median:
                median = prev_median + 10
            medians.append(median)
            freqs_flayer.append(freq)
            prev_median = median
    return pixel_counts, medians, freqs_flayer

def freq_filter(freqs, heights):
    pixel_counts, medians, freqs_flayer = calculate_pixbins(freqs, heights)
    vertical_line_noise = []
    reflection_noise = []
    freq_bins_nonempty = []
    height_bin_size = []
    freq_bins = []
    height_bins = []
    indices_noise = []

    for freq_bin in pixel_counts:
        idx, freq, indices, hgts = freq_bin
        freq_bins.append(freq)
        height_bins.append(len(hgts))
        indices_noise.append(indices)
        max_min = np.max(hgts) - np.min(hgts)
        mean = np.mean(hgts)
        median = np.median(hgts)
        if len(hgts) == 1:
            stdev = 0
            mode_hgts = hgts[0]
            height_bin_size.append(np.sum(hgts))
            freq_bins_nonempty.append(freq)
            skewness = 0
        else:
            description = describe(hgts)
            mode_hgts = mode(hgts)[0]
            stdev = np.sqrt(describe(hgts).variance)
            #Vertical line noise
            if max_min > 2 * mode_hgts:
                vertical_line_noise.append((freq, indices, hgts))
            #Reflection signals
            elif np.any(hgts > 1.8 * np.min(hgts)):
                indices_reflection = indices[hgts > 1.8 * np.min(hgts)]
                reflection_noise.append((freq, indices_reflection, hgts))
            else:
                height_bin_size.append(np.sum(hgts))
                freq_bins_nonempty.append(freq)
            skewness = description.skewness

    noise_idx = np.array([], dtype=np.int64)
    for noise in vertical_line_noise:
        noise_idx = np.union1d(noise_idx, noise[1])
    for noise in reflection_noise:
        noise_idx = np.union1d(noise_idx, noise[1])
    noise_idx = noise_idx.astype(int)
    freqs_filtered = np.delete(freqs, noise_idx)
    heights_filtered = np.delete(heights, noise_idx)
    _, new_medians, new_freqs_flayer = calculate_pixbins(freqs_filtered, heights_filtered)
    return noise_idx, new_freqs_flayer, new_medians

def o_x_separation_df(df: pd.DataFrame | pl.DataFrame, 
                      mode: Literal['O','X']='O', phchoice: Literal['14', '23', '13', '24']='14', site: str = 'TIR') -> pd.DataFrame | pl.DataFrame:
    """
        Separate O and X mode based on phase difference of orthogonal receivers of the CADI system.
        Note that the sign convention(polarity) must be correct, as well as the phase calibration of the system.
    """
    freq = df['freq (Hz)']
    height = df['height (km)']
    dops = df['dopplershift']
    rcv_names = []
    for i in range(8):
        signals_idx = i//2
        if i%2 == 0:
            rcv_names.append(f"sensor{signals_idx+1} real")
        else:
            rcv_names.append(f"sensor{signals_idx+1} imag")
    try:
        signals = df[rcv_names].to_numpy()
    except Exception as e:
        raise ValueError("DataFrame must consist of four receivers") from e

    if isinstance(df, pd.DataFrame):
        freq_o, height_o, dop_o, signals_o = o_x_separation(
            freq, height, dops, signals, mode=mode, phchoice=phchoice, site=site
        )
        out_data = {
            'freq (Hz)': freq_o,
            'height (km)': height_o,
            'dopplershift': dop_o,
        }
        for idx, col in enumerate(rcv_names):
            out_data[col] = signals_o[:, idx]
        return pd.DataFrame(out_data, index=freq_o.index)
    elif isinstance(df, pl.DataFrame):
        dt_series = df['datetime']
        dt_o, freq_o, height_o, dop_o, signals_o = o_x_separation(
            freq, height, dops, signals, mode=mode, phchoice=phchoice, site=site, dt_series=dt_series
        )
        out_data = {
            'datetime': dt_o,
            'freq (Hz)': freq_o,
            'height (km)': height_o,
            'dopplershift': dop_o,
        }
        for idx, col in enumerate(rcv_names):
            out_data[col] = signals_o[:, idx]
        return pl.DataFrame(out_data)
    else:
        raise TypeError("df must be a pandas or polars DataFrame")

def o_x_separation(
    freq_selection: np.ndarray | pd.Series | pl.Series,
    height_selection: np.ndarray | pd.Series | pl.Series,
    dop_selection: np.ndarray | pd.Series | pl.Series,
    sensors_selection: np.ndarray,
    mode: Literal['O', 'X'] = 'O',
    phchoice: Literal['14', '23', '13', '24'] = '14',
    site: str = 'TIR',
    dt_series: pl.Series | None = None,
) -> (
    tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]
    | tuple[pd.Series, pd.Series, pd.Series, np.ndarray]
    | tuple[pl.Series, pl.Series, pl.Series, pl.Series, np.ndarray]
):
    """
    Separate O and X mode echoes based on the phase difference of orthogonal CADI receivers.

    Applies site-specific polarity and phase calibration from ``SiteInfo`` before computing
    the phase difference. Note that the O and X modes may be flipped if the polarity
    information in ``SiteInfo`` is incorrect or if receiver antenna orientations are not
    aligned in the expected directions.

    Parameters
    ----------
    freq_selection : np.ndarray | pd.Series | pl.Series
        Frequency values for each echo.
    height_selection : np.ndarray | pd.Series | pl.Series
        Virtual height values for each echo.
    dop_selection : np.ndarray | pd.Series | pl.Series
        Doppler shift values for each echo.
    sensors_selection : np.ndarray
        2D array of shape ``(N, 8)`` containing real/imaginary components for four receivers.
    mode : Literal['O', 'X'], optional
        Polarization mode to extract (default is ``'O'``).
    phchoice : Literal['14', '23', '13', '24'], optional
        Receiver pair used to compute phase difference (default is ``'14'``).
    site : str, optional
        Site code for loading phase calibration and polarity from ``SiteInfo`` (default is ``'TIR'``).
    dt_series : pl.Series | None, optional
        Datetime series required when inputs are ``pl.Series`` (default is ``None``).

    Returns
    -------
    tuple
        - For ``np.ndarray`` inputs: ``(freq, height, doppler, sensors)`` filtered arrays.
        - For ``pd.Series`` inputs: ``(freq, height, doppler, sensors)`` with filtered ``pd.Series``
          (preserving the index, e.g., datetime index) and filtered ``np.ndarray`` sensors.
        - For ``pl.Series`` inputs: ``(dt_series, freq, height, doppler, sensors)`` with filtered
          ``pl.Series`` and filtered ``np.ndarray`` sensors.

    Raises
    ------
    ValueError
        If ``dt_series`` is ``None`` for ``pl.Series`` inputs, or if ``mode`` or ``phchoice``
        is invalid.
    """
    if isinstance(freq_selection, pl.Series) and dt_series is None:
        raise ValueError("dt_series must be provided when freq_selection is a polars Series")
    if mode not in ['O', 'X']:
        raise ValueError("Only O and X modes are available")
    if phchoice not in ['14', '23', '13', '24']:
        raise ValueError("Only phase difference 1-3, 1-4, 2-3, and 2-4 are available")
        #Site Info, loaded from siteinfo.py
    from cadilib.utils.siteinfo import SiteInfo
    site_info = SiteInfo.get_from_file(site)

    if site_info is not None:
        PH2_corr = site_info.ph_corr[0] * np.pi / 180
        PH4_corr = site_info.ph_corr[1] * np.pi / 180
        polarity = site_info.polarity
    else:
        PH2_corr = 0
        PH4_corr = 0
        polarity = [1,-1,1,-1]
    sensor1_phase = np.angle(sensors_selection[:, 0] * polarity[0] + 1j * sensors_selection[:, 1] * polarity[0])
    sensor2_phase = np.angle(sensors_selection[:, 2] * polarity[1] + 1j * sensors_selection[:, 3] * polarity[1])
    sensor3_phase = np.angle(sensors_selection[:, 4] * polarity[2] + 1j * sensors_selection[:, 5] * polarity[2])
    sensor4_phase = np.angle(sensors_selection[:, 6] * polarity[3] + 1j * sensors_selection[:, 7] * polarity[3])
    sensor2_phase = sensor2_phase + PH2_corr
    sensor4_phase = sensor4_phase + PH4_corr
    if phchoice == '14':
        phdiff = sensor1_phase - sensor4_phase
    elif phchoice == '13':
        phdiff = sensor1_phase - sensor3_phase
    elif phchoice == '23':
        phdiff = sensor2_phase - sensor3_phase
    else:
        phdiff = sensor2_phase - sensor4_phase
    phdiff[phdiff < np.pi] += 2*np.pi
    phdiff[phdiff > np.pi] -= 2*np.pi
    if mode == 'O':
        if isinstance(freq_selection, (np.ndarray, pd.Series)):
            return freq_selection[phdiff > 0], height_selection[phdiff > 0], dop_selection[phdiff > 0], sensors_selection[phdiff > 0]
        elif isinstance(freq_selection, pl.Series):
            return dt_series.filter(phdiff > 0), freq_selection.filter(phdiff > 0), height_selection.filter(phdiff > 0), dop_selection.filter(phdiff > 0), sensors_selection[phdiff > 0]
    else:
        if isinstance(freq_selection, (np.ndarray, pd.Series)):
            return freq_selection[phdiff < 0], height_selection[phdiff < 0], dop_selection[phdiff < 0], sensors_selection[phdiff < 0]
        elif isinstance(freq_selection, pl.Series):
            return dt_series.filter(phdiff < 0), freq_selection.filter(phdiff < 0), height_selection.filter(phdiff < 0), dop_selection.filter(phdiff < 0), sensors_selection[phdiff < 0]

def bin_edges(x):
    x = np.sort(np.unique(x))
    dx = np.diff(x)
    edges = np.concatenate([[x[0] - dx[0]/2], x[:-1], [x[-1] + dx[-1]/2]])
    return edges

def autoscale(freqs, heights, freq_list, height_list, n_dilations=2, n_erosions=2, interp_points=125):
    f_edges, h_edges = bin_edges(freq_list), bin_edges(height_list)
    freqs_omode, height_omode = freqs[heights >= 150], heights[heights >= 150]
    hist, f_edgesout, h_edgesout = np.histogram2d(freqs_omode, height_omode, bins=[f_edges, h_edges])
    image = hist.T
    image_binary = np.copy(image)

    dilated_image_binary = np.copy(image_binary)
    for n in range(n_dilations):
        dilated_image_binary = ndimage.binary_dilation(dilated_image_binary)
    labeled_binary_img = measure.label(dilated_image_binary, background=0, connectivity=2)
    labels, counts = np.unique_counts(labeled_binary_img)
    labels = labels[1:]
    counts = counts[1:]
    filtered_binary_image = np.copy(labeled_binary_img)
    filtered_binary_image[filtered_binary_image != (np.argmax(counts) + 1)] = 0
    filtered_binary_image[filtered_binary_image == (np.argmax(counts) + 1)] = 1
    for n in range(n_erosions):
        filtered_binary_image = ndimage.binary_erosion(filtered_binary_image)
    freq_output = np.array(freq_list)[sorted(np.where(filtered_binary_image == True)[1])]
    height_output = height_list[np.where(filtered_binary_image == True)[0]]
    unique_freqs, idxs = np.unique(freq_output, return_index=True)
    unique_height = height_output[idxs]
    interp_input = np.linspace(unique_freqs.min(), unique_freqs.max(), interp_points)
    height_interp = np.interp(interp_input, unique_freqs, unique_height)
    if (len(unique_freqs) >= 2) and (len(unique_height) >=2):
        spline = CubicSpline(unique_freqs, unique_height)
        spline_y = spline(interp_input)
        spline_x = interp_input
        dndh = np.gradient(spline_y, spline_x)
    else:
        spline_y = []
        spline_x = []
        dndh = []
    output = {
        'freq_output': freq_output,
        'height_output': height_output,
        'unique_freqs': unique_freqs,
        'unique_heights': unique_height,
        'spline_x': spline_x,
        'spline_y': spline_y,
        'grad': dndh,
    }
    return output
