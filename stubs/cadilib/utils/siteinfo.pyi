from _typeshed import Incomplete
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

DEFAULT_SITES: Incomplete

def get_sites_json_path() -> Path:
    """
    Return the platform-specific path to the ``sites.json`` configuration file.

    Uses ``user_data_path(appname='cadilib', appauthor=False)`` on Windows and
    ``user_config_path(appname='cadilib', appauthor=False)`` on other platforms,
    ensuring the parent directory exists.

    Returns
    -------
    Path
        Path to ``sites.json``.
    """

def load_sites_file() -> dict:
    """
    Load and cache the site configuration dictionary from ``sites.json``.

    If ``sites.json`` does not exist at :func:`get_sites_json_path`, it is
    created with ``DEFAULT_SITES`` and ``DEFAULT_SITES`` is returned. Results
    are cached with ``functools.lru_cache(maxsize=None)``.

    Returns
    -------
    dict
        Mapping of site names to their configuration dictionaries.
    """

@dataclass
class SiteInfo:
    """
    Site-specific ionosonde configuration and timezone metadata.

    Attributes
    ----------
    FH : float
        Electron gyrofrequency at the site (MHz).
    dip : float
        Magnetic dip angle (degrees).
    site : str
        Site identifier code (e.g., ``'TIR'``, ``'ALD'``, ``'TFR'``, ``'MOC'``).
    short_site : str
        Two-character site abbreviation used in file naming.
    ph_corr : list[float]
        Phase calibration corrections ``[PH2_corr, PH4_corr]`` in degrees.
    polarity : list[float]
        Receiver polarity multipliers for the four channels.
    site_separation : list[float]
        Antenna pair separations ``[EW, NS]`` in meters.
    """

    FH: float
    dip: float
    site: str
    short_site: str
    ph_corr: list[float]
    polarity: list[float]
    site_separation: list[float]

    def get_tzinfo(self, dtime: datetime) -> ZoneInfo:
        """
        Return the ``ZoneInfo`` timezone associated with the site at ``dtime``.

        For ``'TIR'``, returns ``ZoneInfo('Asia/Kolkata')`` for timestamps before
        ``2020-01-01`` and ``ZoneInfo('UTC')`` for timestamps on or after
        ``2020-01-01`` (preserving ``dtime.tzinfo`` during comparison if set).
        For all other sites, returns ``ZoneInfo('Asia/Kolkata')``.

        Parameters
        ----------
        dtime : datetime
            Observation timestamp.

        Returns
        -------
        ZoneInfo
            Timezone for the site at ``dtime``.
        """

    def get_tzstr(self, dtime: datetime) -> str:
        """
        Return the timezone label (``'UT'`` or ``'LT'``) for the site at ``dtime``.

        Parameters
        ----------
        dtime : datetime
            Observation timestamp.

        Returns
        -------
        str
            ``'UT'`` if :meth:`get_tzinfo` resolves to UTC, otherwise ``'LT'``.
        """

    @classmethod
    def from_file(cls, site_name: str) -> SiteInfo:
        """
        Load a ``SiteInfo`` instance for ``site_name`` from ``sites.json``.

        Parameters
        ----------
        site_name : str
            Key identifying the site in ``sites.json``.

        Returns
        -------
        SiteInfo
            Populated ``SiteInfo`` instance.

        Raises
        ------
        KeyError
            If ``site_name`` is not present in ``sites.json``.
        """

    @classmethod
    def get_from_file(cls, site_name: str, default=None) -> SiteInfo | None:
        """
        Load a ``SiteInfo`` instance for ``site_name``, returning ``default`` if missing.

        Parameters
        ----------
        site_name : str
            Key identifying the site in ``sites.json``.
        default : Any, optional
            Value returned if ``site_name`` is not found (default is ``None``).

        Returns
        -------
        SiteInfo | None
            Populated ``SiteInfo`` instance, or ``default`` if not found.
        """
