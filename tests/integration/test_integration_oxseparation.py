import numpy as np
import pandas as pd
import polars as pl
import pytest

from cadilib.ionogramfiltering.noisereduction import o_x_separation, o_x_separation_df
from cadilib.utils.pandasutils import PandasUtils
from cadilib.utils.polarsutils import PolarsUtils


class TestIntegrationOXSeparation:
    """Integration tests for o_x_separation and o_x_separation_df with pandas, polars, and numpy."""

    @staticmethod
    def _assert_ox_df_equal(df_pandas: pd.DataFrame, df_polars: pl.DataFrame):
        assert isinstance(df_pandas, pd.DataFrame)
        assert isinstance(df_polars, pl.DataFrame)
        assert len(df_pandas) == len(df_polars), "Row counts should match between pandas and polars"
        assert len(df_pandas) > 0, "Filtered O/X separation output should not be empty"

        pandas_cols = set(df_pandas.columns)
        polars_cols = set(df_polars.columns)
        polars_cols.discard("datetime")
        assert pandas_cols == polars_cols, f"Column names should match. Pandas: {pandas_cols}, Polars: {polars_cols}"

        pandas_dt = pd.to_datetime(df_pandas.index.to_series().reset_index(drop=True), utc=True).values
        polars_dt = pd.to_datetime(df_polars["datetime"].to_pandas(), utc=True).values
        assert np.array_equal(pandas_dt, polars_dt), "Datetime index/column should match in order"

        for col in pandas_cols:
            pd_vals = df_pandas[col].to_numpy()
            pl_vals = df_polars[col].to_numpy()
            if np.issubdtype(pd_vals.dtype, np.floating):
                assert np.allclose(pd_vals, pl_vals, equal_nan=True), f"Column {col} values should match"
            else:
                assert np.array_equal(pd_vals, pl_vals), f"Column {col} values should match"

    @pytest.mark.parametrize("mode", ["O", "X"])
    def test_o_x_separation_df_real_md4(self, test_real_md4, test_py_rs_readers, mode):
        """Verify o_x_separation_df produces equivalent pandas and polars DataFrames on real MD4 data."""
        for reader in test_py_rs_readers:
            cadi_data = reader.read_raw_data(test_real_md4)
            df_pd_dop, _ = PandasUtils.create_pandas_from_arrays(cadi_data, radar_type="cadi")
            df_pl_dop, _ = PolarsUtils.create_polars_from_arrays(cadi_data, radar_type="cadi")

            out_pd = o_x_separation_df(df_pd_dop, mode=mode)
            out_pl = o_x_separation_df(df_pl_dop, mode=mode)

            self._assert_ox_df_equal(out_pd, out_pl)

    @pytest.mark.parametrize("mode", ["O", "X"])
    def test_o_x_separation_series_real_md4(self, test_real_md4, test_py_rs_readers, mode):
        """Verify o_x_separation handles pandas Series (with datetime index) consistently with polars Series and numpy arrays."""
        rcv_cols = [
            f"sensor{i // 2 + 1} {'real' if i % 2 == 0 else 'imag'}"
            for i in range(8)
        ]

        for reader in test_py_rs_readers:
            cadi_data = reader.read_raw_data(test_real_md4)
            df_pd_dop, _ = PandasUtils.create_pandas_from_arrays(cadi_data, radar_type="cadi")
            df_pl_dop, _ = PolarsUtils.create_polars_from_arrays(cadi_data, radar_type="cadi")

            signals_np = df_pd_dop[rcv_cols].to_numpy()

            # Pandas Series inputs
            freq_pd, height_pd, dop_pd, sig_pd = o_x_separation(
                df_pd_dop["freq (Hz)"],
                df_pd_dop["height (km)"],
                df_pd_dop["dopplershift"],
                signals_np,
                mode=mode,
            )

            # Polars Series inputs
            dt_pl, freq_pl, height_pl, dop_pl, sig_pl = o_x_separation(
                df_pl_dop["freq (Hz)"],
                df_pl_dop["height (km)"],
                df_pl_dop["dopplershift"],
                df_pl_dop[rcv_cols].to_numpy(),
                mode=mode,
                dt_series=df_pl_dop["datetime"],
            )

            # NumPy array inputs
            freq_np, height_np, dop_np, sig_np = o_x_separation(
                df_pd_dop["freq (Hz)"].to_numpy(),
                df_pd_dop["height (km)"].to_numpy(),
                df_pd_dop["dopplershift"].to_numpy(),
                signals_np,
                mode=mode,
            )

            assert isinstance(freq_pd, pd.Series)
            assert isinstance(height_pd, pd.Series)
            assert isinstance(dop_pd, pd.Series)
            assert isinstance(sig_pd, np.ndarray)

            assert len(freq_pd) == len(freq_pl) == len(freq_np)
            assert freq_pd.index.equals(height_pd.index)
            assert freq_pd.index.equals(dop_pd.index)

            pd_dt = pd.to_datetime(freq_pd.index.to_series().reset_index(drop=True), utc=True).values
            pl_dt = pd.to_datetime(dt_pl.to_pandas(), utc=True).values
            assert np.array_equal(pd_dt, pl_dt)

            assert np.allclose(freq_pd.to_numpy(), freq_pl.to_numpy())
            assert np.allclose(freq_pd.to_numpy(), freq_np)
            assert np.allclose(height_pd.to_numpy(), height_pl.to_numpy())
            assert np.allclose(height_pd.to_numpy(), height_np)
            assert np.allclose(dop_pd.to_numpy(), dop_pl.to_numpy())
            assert np.allclose(dop_pd.to_numpy(), dop_np)
            assert np.allclose(sig_pd, sig_pl)
            assert np.allclose(sig_pd, sig_np)
