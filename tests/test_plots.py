import plots


def test_figures_have_labels(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)                       # save() writes into ./figures
    fake = plots.fake_results()
    for fig in (plots.plot_price_fan(fake["gas"]), plots.plot_profit_hist(fake["Z"]),
                plots.plot_shutdown_months(fake["running"])):
        ax = fig.axes[0]
        assert ax.get_xlabel() and ax.get_ylabel() and ax.get_title()
    plots.save(plots.plot_price_fan(fake["gas"]), "test_fan")
    assert (tmp_path / "figures" / "test_fan.png").exists()
