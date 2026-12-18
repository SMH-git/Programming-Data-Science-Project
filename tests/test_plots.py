# Rough draft of the figure tests. Ayesha (Member 6) updates them along with plots.py
import plots


def test_figures_have_labels(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)                       # save() writes into ./figures
    fake = plots.fake_results()
    figs = (plots.plot_price_fan(fake["gas"], [11.0, 12.0, 13.0], 19.0),
            plots.plot_price_fan(fake["gas"]),
            plots.plot_real_months(fake["months"]),
            plots.plot_profit_hist(fake["Z"], fake["Z_no_rule"]),
            plots.plot_h2_effect(fake["sweep"]))
    for fig in figs:
        for ax in fig.axes:
            assert ax.get_xlabel() or ax.get_ylabel()
            assert ax.get_title() or ax.get_ylabel()
    plots.save(figs[0], "test_fan")
    assert (tmp_path / "figures" / "test_fan.png").exists()
