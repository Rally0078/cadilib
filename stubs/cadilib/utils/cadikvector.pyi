import numpy as np
import pandas as pd
from cadilib.utils.pandasutils import PandasUtils as PandasUtils
from copy import deepcopy as deepcopy

def compute_xpha_only(
    df: pd.DataFrame,
    freq_list: list[float] | np.ndarray,
    site: str = 'TIR',
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Compute pairwise cross-powers and cross-phases for CADI receiver channels.

    Filters out rows where any receiver has zero real and imaginary components or
    where cross-phases exceed the physical phase limit for the site's antenna
    separation.

    Parameters
    ----------
    df : pd.DataFrame
        Input CADI DataFrame with a datetime index and columns ``'freq (Hz)'`` and
        ``'sensor{1..4} real'`` / ``'sensor{1..4} imag'``.
    freq_list : list[float] | np.ndarray
        Frequency bins (in Hz) from the raw data.
    site : str, optional
        Site code for loading phase calibration, polarity, and antenna separation
        from ``SiteInfo`` (default is ``'TIR'``).

    Returns
    -------
    xpow : pd.DataFrame
        Cross-powers (``'x1'``, ``'x2'``) indexed by the filtered datetime index.
    xpha : pd.DataFrame
        Calibrated cross-phases in radians (``'x1'``, ``'x2'``) indexed by the
        filtered datetime index.
    """

def compute_xpha_full(
    df: pd.DataFrame,
    freq_list: list[float] | np.ndarray,
    site: str = 'TIR',
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Compute cross-powers and cross-phases and return the filtered input DataFrame.

    Rejects rows with zeroed receiver samples or cross-phases outside the
    maximum theoretical phase difference ``k * d`` for each frequency bin.

    Parameters
    ----------
    df : pd.DataFrame
        Input CADI DataFrame with a datetime index and columns ``'freq (Hz)'`` and
        ``'sensor{1..4} real'`` / ``'sensor{1..4} imag'``.
    freq_list : list[float] | np.ndarray
        Frequency bins (in Hz) from the raw data.
    site : str, optional
        Site code for loading phase calibration, polarity, and antenna separation
        from ``SiteInfo`` (default is ``'TIR'``).

    Returns
    -------
    output_df : pd.DataFrame
        Filtered copy of ``df`` retaining its datetime index.
    output_xpow : pd.DataFrame
        Filtered cross-powers (``'x1'``, ``'x2'``) with the matching datetime index.
    output_xpha : pd.DataFrame
        Filtered cross-phases in radians (``'x1'``, ``'x2'``) with the matching
        datetime index.
    """

def compute_kvector(
    df: pd.DataFrame,
    freq_list: list[float] | np.ndarray,
    sort_by_freq: bool = False,
    points_thres: int = 5,
    site: str = 'TIR',
) -> tuple[pd.DataFrame, pd.Series, pd.Series, pd.Series, pd.DataFrame, pd.DataFrame]:
    """
    Compute the wavevector ``(kx, ky, kz)`` for a single-timestamp CADI observation.

    Parameters
    ----------
    df : pd.DataFrame
        Input CADI DataFrame for a single observation timestamp. The timestamp must
        be stored in ``df.index`` with at most one unique value.
    freq_list : list[float] | np.ndarray
        Frequency bins (in Hz) from the raw data.
    sort_by_freq : bool, optional
        If ``True``, group and order outputs by frequency bin and keep only bins
        with at least ``points_thres`` valid echoes (default is ``False``).
    points_thres : int, optional
        Minimum number of samples per frequency bin when ``sort_by_freq`` is
        ``True`` (default is ``5``).
    site : str, optional
        Site code for loading site configuration from ``SiteInfo`` (default is ``'TIR'``).

    Returns
    -------
    k_out_with_ts : pd.DataFrame
        DataFrame with columns ``['kx', 'ky', 'kz']`` indexed by the datetime index.
    output_freqs : pd.Series
        Frequencies (Hz) corresponding to each row, indexed by the datetime index.
    output_heights : pd.Series
        Virtual heights (km) corresponding to each row, indexed by the datetime index.
    output_dops : pd.Series
        Doppler shifts corresponding to each row, indexed by the datetime index.
    output_signals : pd.DataFrame
        Receiver real/imaginary signal columns indexed by the datetime index.
    output_xpow : pd.DataFrame
        Pairwise cross-powers (``'x1'``, ``'x2'``) indexed by the datetime index.

    Raises
    ------
    ValueError
        If ``df.index`` contains more than one unique timestamp.
    """

def compute_vel(
    df: pd.DataFrame,
    freq_list: list[float] | np.ndarray,
    points_thres: int = 5,
    site: str = 'TIR',
) -> tuple[pd.DataFrame, pd.Series, pd.Series, pd.Series, pd.DataFrame, pd.DataFrame]:
    """
    Compute drift velocity ``(vx, vy, vz)`` per frequency bin.

    Uses ``compute_kvector(..., sort_by_freq=True)`` and solves for the drift
    velocity vector via pseudo-inversion of ``k / pi`` against Doppler shift.

    Parameters
    ----------
    df : pd.DataFrame
        Input CADI DataFrame for a single observation timestamp stored in ``df.index``.
    freq_list : list[float] | np.ndarray
        Frequency bins (in Hz) from the raw data.
    points_thres : int, optional
        Minimum number of valid echoes required per frequency bin (default is ``5``).
    site : str, optional
        Site code for loading site configuration from ``SiteInfo`` (default is ``'TIR'``).

    Returns
    -------
    df_output : pd.DataFrame
        DataFrame with columns ``['freq (Hz)', 'vx', 'vy', 'vz', 'n_points']``
        indexed by ``df.index.unique()``.
    output_freqs : pd.Series
        Frequencies (Hz) corresponding to each k-vector row, indexed by datetime.
    output_heights : pd.Series
        Virtual heights (km) corresponding to each k-vector row, indexed by datetime.
    output_dops : pd.Series
        Doppler shifts corresponding to each k-vector row, indexed by datetime.
    output_signals : pd.DataFrame
        Receiver signal columns corresponding to each k-vector row, indexed by datetime.
    output_xpow : pd.DataFrame
        Pairwise cross-powers corresponding to each k-vector row, indexed by datetime.
    """

def compute_xy(
    df: pd.DataFrame,
    freq_list: list[float] | np.ndarray,
    sort_by_freq: bool = False,
    points_thres: int = 5,
    site: str = 'TIR',
) -> tuple[pd.DataFrame, pd.Series, pd.Series, pd.Series, pd.DataFrame, pd.DataFrame]:
    """
    Compute echolocation coordinates ``(xpos, ypos, zpos)`` and arrival angles.

    Parameters
    ----------
    df : pd.DataFrame
        Input CADI DataFrame for a single observation timestamp stored in ``df.index``.
    freq_list : list[float] | np.ndarray
        Frequency bins (in Hz) from the raw data.
    sort_by_freq : bool, optional
        If ``True``, group and order k-vector outputs by frequency bin (default is ``False``).
    points_thres : int, optional
        Minimum number of samples per frequency bin when ``sort_by_freq`` is
        ``True`` (default is ``5``).
    site : str, optional
        Site code for loading site configuration from ``SiteInfo`` (default is ``'TIR'``).

    Returns
    -------
    df_output : pd.DataFrame
        DataFrame with columns ``['xpos', 'ypos', 'zpos', 'zenith', 'azimuth']``
        indexed by the datetime index.
    output_freqs : pd.Series
        Frequencies (Hz) corresponding to each row, indexed by datetime.
    output_heights : pd.Series
        Virtual heights (km) corresponding to each row, indexed by datetime.
    output_dops : pd.Series
        Doppler shifts corresponding to each row, indexed by datetime.
    output_signals : pd.DataFrame
        Receiver signal columns corresponding to each row, indexed by datetime.
    output_xpow : pd.DataFrame
        Pairwise cross-powers corresponding to each row, indexed by datetime.
    """
