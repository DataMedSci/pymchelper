"""Tests for plotting two-dimensional pages with a logarithmic color scale."""
from argparse import Namespace
from pathlib import Path

import numpy as np
import pytest

from pymchelper.estimator import Estimator
from pymchelper.page import Page
from pymchelper.writers.plots import ImageWriter


def test_log_scale_without_positive_values(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """Only the empty page should fall back to a linear scale."""
    import matplotlib.pyplot as plt

    estimator = Estimator()
    estimator.x = estimator.x._replace(n=2, min_val=0., max_val=2., name="X")
    estimator.y = estimator.y._replace(n=2, min_val=0., max_val=2., name="Y")
    page = Page(estimator)
    page.name = "Dose"
    writer = ImageWriter(str(tmp_path / "dose.png"), Namespace(log=["z"], colormap=ImageWriter.default_colormap))

    for data, scale in [(np.zeros(4), "linear"), (np.array([0., 1., 2., 10.]), "log")]:
        page.data_raw = data
        fig = writer.get_page_figure(page)
        try:
            assert fig.axes[1].get_yscale() == scale
            fig.savefig(tmp_path / f"{scale}.png")
        finally:
            plt.close(fig)

    assert caplog.text.count("No positive values") == 1
