import numpy as np
import polars as pl

def compute_xpha_only(
    df: pl.DataFrame,
    freq_list: list[float] | np.ndarray,
    site: str = 'TIR',
) -> tuple[pl.DataFrame, pl.DataFrame]:
    """
    Compute pairwise cross-powers and cross-phases for CADI receiver channels using Polars.

    Filters out rows where any receiver has zero real and imaginary components or
    where cross-phases exceed the physical phase limit for the site's antenna
    separation.

    Parameters
    ----------
    df : pl.DataFrame
        Input CADI DataFrame containing a ``'datetime'`` column, ``'freq (Hz)'``,
        and ``'sensor{1..4} real'`` / ``'sensor{1..4} imag'`` columns.
    freq_list : list[float] | np.ndarray
        Frequency bins (in Hz) from the raw data.
    site : str, optional
        Site code for loading phase calibration, polarity, and antenna separation
        from ``SiteInfo`` (default is ``'TIR'``).

    Returns
    -------
    xpow : pl.DataFrame
        DataFrame with cross-power columns ``'x1'`` and ``'x2'``.
    xpha : pl.DataFrame
        DataFrame with calibrated cross-phase columns ``'x1'`` and ``'x2'`` in radians.
    """

def compute_xpha_full(
    df: pl.DataFrame,
    freq_list: list[float] | np.ndarray,
    site: str = 'TIR',
) -> tuple[pl.DataFrame, pl.DataFrame, pl.DataFrame]:
    """
    Compute cross-powers and cross-phases and return the filtered Polars DataFrame.

    Rejects rows with zeroed receiver samples or cross-phases outside the
    maximum theoretical phase difference ``k * d`` for each frequency bin.

    Parameters
    ----------
    df : pl.DataFrame
        Input CADI DataFrame containing a ``'datetime'`` column, ``'freq (Hz)'``,
        and ``'sensor{1..4} real'`` / ``'sensor{1..4} imag'`` columns.
    freq_list : list[float] | np.ndarray
        Frequency bins (in Hz) from the raw data.
    site : str, optional
        Site code for loading phase calibration, polarity, and antenna separation
        from ``SiteInfo`` (default is ``'TIR'``).

    Returns
    -------
    output_df : pl.DataFrame
        Filtered copy of ``df`` retaining the ``'datetime'`` column.
    output_xpow : pl.DataFrame
        Filtered cross-powers (``'x1'``, ``'x2'``).
    output_xpha : pl.DataFrame
        Filtered cross-phases in radians (``'x1'``, ``'x2'``).
    """

def compute_kvector(
    df: pl.DataFrame,
    freq_list: list[float] | np.ndarray,
    sort_by_freq: bool = False,
    points_thres: int = 5,
    site: str = 'TIR',
) -> tuple[pl.DataFrame, pl.Series, pl.Series, pl.Series, pl.DataFrame, pl.DataFrame]:
    """
    Compute the wavevector ``(kx, ky, kz)`` for a single-timestamp CADI observation.

    Parameters
    ----------
    df : pl.DataFrame
        Input CADI DataFrame for a single observation timestamp. Because Polars
        DataFrames have no index, the timestamp must be provided as an explicit
        ``'datetime'`` column with at most one unique value.
    freq_list : list[float] | np.ndarray
        Frequency bins (in Hz) from the raw data.
    sort_by_freq : bool, optional
        If ``True``, sort outputs by frequency and keep only frequency bins with
        at least ``points_thres`` valid echoes (default is ``False``).
    points_thres : int, optional
        Minimum number of samples per frequency bin when ``sort_by_freq`` is
        ``True`` (default is ``5``).
    site : str, optional
        Site code for loading site configuration from ``SiteInfo`` (default is ``'TIR'``).

    Returns
    -------
    k_out : pl.DataFrame
        DataFrame with columns ``['datetime', 'kx', 'ky', 'kz']`` (preserving the
        ``'datetime'`` column and its timezone metadata), or an empty DataFrame with
        schema ``['kx', 'ky', 'kz']`` if no valid points remain.
    output_freqs : pl.Series
        Frequencies (Hz) corresponding to each row.
    output_heights : pl.Series
        Virtual heights (km) corresponding to each row.
    output_dops : pl.Series
        Doppler shifts corresponding to each row.
    output_signals : pl.DataFrame
        Receiver real/imaginary signal columns.
    output_xpow : pl.DataFrame
        Pairwise cross-powers (``'x1_pow'``, ``'x2_pow'``).

    Raises
    ------
    ValueError
        If ``df['datetime']`` contains more than one unique timestamp.
    """

def compute_vel(
    df: pl.DataFrame,
    freq_list: list[float] | np.ndarray,
    points_thres: int = 5,
    site: str = 'TIR',
) -> tuple[pl.DataFrame, pl.Series, pl.Series, pl.Series, pl.DataFrame, pl.DataFrame]:
    """
    Compute drift velocity ``(vx, vy, vz)`` per frequency bin.

    Uses ``compute_kvector(..., sort_by_freq=True)`` and solves for the drift
    velocity vector per frequency group via pseudo-inversion of ``k / pi``
    against Doppler shift.

    Parameters
    ----------
    df : pl.DataFrame
        Input CADI DataFrame for a single observation timestamp with an explicit
        ``'datetime'`` column.
    freq_list : list[float] | np.ndarray
        Frequency bins (in Hz) from the raw data.
    points_thres : int, optional
        Minimum number of valid echoes required per frequency bin (default is ``5``).
    site : str, optional
        Site code for loading site configuration from ``SiteInfo`` (default is ``'TIR'``).

    Returns
    -------
    df_output : pl.DataFrame
        DataFrame with columns ``['datetime', 'freq (Hz)', 'vx', 'vy', 'vz', 'n_points']``
        sorted by ``'freq (Hz)'``, preserving the ``'datetime'`` column and timezone.
    output_freqs : pl.Series
        Frequencies (Hz) corresponding to each k-vector row.
    output_heights : pl.Series
        Virtual heights (km) corresponding to each k-vector row.
    output_dops : pl.Series
        Doppler shifts corresponding to each k-vector row.
    output_signals : pl.DataFrame
        Receiver signal columns corresponding to each k-vector row.
    output_xpow : pl.DataFrame
        Pairwise cross-powers (``'x1_pow'``, ``'x2_pow'``) corresponding to each
        k-vector row.
    """

def compute_xy(
    df: pl.DataFrame,
    freq_list: list[float] | np.ndarray,
    sort_by_freq: bool = False,
    points_thres: int = 5,
    site: str = 'TIR',
) -> tuple[pl.DataFrame, pl.Series, pl.Series, pl.Series, pl.DataFrame, pl.DataFrame]:
    """
    Compute echolocation coordinates ``(xpos, ypos, zpos)`` and arrival angles.

    Parameters
    ----------
    df : pl.DataFrame
        Input CADI DataFrame for a single observation timestamp with an explicit
        ``'datetime'`` column.
    freq_list : list[float] | np.ndarray
        Frequency bins (in Hz) from the raw data.
    sort_by_freq : bool, optional
        If ``True``, sort k-vector outputs by frequency bin (default is ``False``).
    points_thres : int, optional
        Minimum number of samples per frequency bin when ``sort_by_freq`` is
        ``True`` (default is ``5``).
    site : str, optional
        Site code for loading site configuration from ``SiteInfo`` (default is ``'TIR'``).

    Returns
    -------
    df_output : pl.DataFrame
        DataFrame with columns ``['datetime', 'xpos', 'ypos', 'zpos', 'zenith', 'azimuth']``.
    output_freqs : pl.Series
        Frequencies (Hz) corresponding to each row.
    output_heights : pl.Series
        Virtual heights (km) corresponding to each row.
    output_dops : pl.Series
        Doppler shifts corresponding to each row.
    output_signals : pl.DataFrame
        Receiver signal columns corresponding to each row.
    output_xpow : pl.DataFrame
        Pairwise cross-powers (``'x1_pow'``, ``'x2_pow'``) corresponding to each row.
    """
