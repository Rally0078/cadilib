from typing import Literal
import numpy as np
import pandas as pd
import polars as pl

def calculate_pixbins(freqs, heights): ...
def freq_filter(freqs, heights): ...

def o_x_separation_df(
    df: pd.DataFrame | pl.DataFrame,
    mode: Literal['O', 'X'] = 'O',
    phchoice: Literal['14', '23', '13', '24'] = '14',
    site: str = 'TIR',
) -> pd.DataFrame | pl.DataFrame:
    """
    Separate O and X mode echoes in a CADI DataFrame based on orthogonal receiver phase differences.

    Applies site-specific polarity and phase calibration from ``SiteInfo`` via
    :func:`o_x_separation`. Note that the O and X modes may be flipped if the
    polarity information in ``SiteInfo`` is incorrect or if receiver antenna
    orientations are not aligned in the expected directions.

    Parameters
    ----------
    df : pd.DataFrame | pl.DataFrame
        Input CADI DataFrame containing ``'freq (Hz)'``, ``'height (km)'``,
        ``'dopplershift'``, and the eight receiver columns
        (``'sensor{1..4} real'`` and ``'sensor{1..4} imag'``).
        For ``pd.DataFrame``, the timestamp must be in ``df.index``.
        For ``pl.DataFrame``, the timestamp must be in a ``'datetime'`` column.
    mode : Literal['O', 'X'], optional
        Polarization mode to extract (default is ``'O'``).
    phchoice : Literal['14', '23', '13', '24'], optional
        Receiver pair used to compute phase difference (default is ``'14'``).
    site : str, optional
        Site code for loading phase calibration and polarity from ``SiteInfo``
        (default is ``'TIR'``).

    Returns
    -------
    pd.DataFrame | pl.DataFrame
        Filtered DataFrame of the same type as ``df`` containing ``'freq (Hz)'``,
        ``'height (km)'``, ``'dopplershift'``, and ``'sensor{1..4} real/imag'``.
        A ``pd.DataFrame`` output preserves the filtered datetime index; a
        ``pl.DataFrame`` output includes the filtered ``'datetime'`` column.

    Raises
    ------
    ValueError
        If ``df`` is missing any of the four receiver real/imag column pairs, or
        if ``mode`` or ``phchoice`` is invalid.
    TypeError
        If ``df`` is neither a ``pd.DataFrame`` nor a ``pl.DataFrame``.
    """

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

def bin_edges(x): ...
def autoscale(freqs, heights, freq_list, height_list, n_dilations: int = 2, n_erosions: int = 2, interp_points: int = 125): ...
