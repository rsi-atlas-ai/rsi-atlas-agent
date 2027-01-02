"""Paired changes in public validation error. Positive gains favor the second file."""

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np


def episodes(public, path):
    """Validate each file before aligning residuals by panel and sample ID."""
    module = importlib.util.spec_from_file_location("visible", public / "visible.py")
    check = importlib.util.module_from_spec(module)
    module.loader.exec_module(check)
    expected = check.visible(public, path)
    targets = json.loads((public / "assets/validation_targets.json").read_text())[
        "labels"
    ]
    rows = json.loads(path.read_text())["records"]
    index = {(r["seed"], r["sample_id"]): r["prediction"] for r in rows}
    keys = sorted(targets)
    errors = np.array(
        [
            [np.subtract(index[int(seed), k], targets[k]["target"]) for k in keys]
            for seed in expected
        ]
    )
    sites = np.array([targets[k]["site"] for k in keys])
    result = station_errors(errors, sites)
    if not np.allclose(
        np.sqrt(result[:, :, 0].mean(axis=1)),
        list(expected.values()),
        atol=1e-12,
        rtol=0,
    ):
        raise ValueError("Independent station aggregation disagrees with visible.py")
    return errors, sites, keys


def load_errors(public, path):
    errors, sites, _ = episodes(public, path)
    return station_errors(errors, sites)


def station_errors(errors, sites):
    """Return total, level and shape MSE for each panel and station."""
    site = np.asarray(sites)
    if (
        errors.ndim != 3
        or errors.shape[1] != len(site)
        or not site.size
        or not errors.shape[2]
    ):
        raise ValueError("Expected panels of episode errors and matching sites")
    daily = errors.mean(axis=-1)
    pieces = np.stack(
        (np.mean(errors**2, axis=-1), daily**2, np.var(errors, axis=-1)), axis=-1
    )
    return np.stack(
        [pieces[:, site == s].mean(axis=1) for s in sorted(set(sites))], axis=1
    )


def draws(n):
    """The same station appears in both methods, panels and diagnostic subsets."""
    return np.random.Generator(np.random.PCG64(20270102)).integers(n, size=(20000, n))


def gain(control, candidate, indices):
    """Last axis of indices is the resampled set of sites. Keep panels separate."""

    def rmse(data):
        return np.sqrt(data[:, indices, 0].mean(axis=-1))

    return rmse(control) - rmse(candidate)


def interval(changes):
    return np.quantile(changes, [0.025, 0.975]).tolist()


def paired(control, candidate, names=None):
    if control.shape != candidate.shape:
        raise ValueError("Unpaired results")
    n = control.shape[1]
    per_panel = gain(control, candidate, np.arange(n))
    per_site = np.sqrt(control[:, :, 0]) - np.sqrt(candidate[:, :, 0])
    result = {
        "stations": n,
        "panel_rmse_gain_degC": per_panel.tolist(),
        "mean_gain_degC": float(per_panel.mean()),
        "paired_site_interval_degC": interval(
            gain(control, candidate, draws(n)).mean(0)
        ),
        "median_site_gain_degC": float(np.median(per_site.mean(0))),
        "sites_improved": int(np.sum(per_site.mean(0) > 0)),
        "level_mse_reduction_degC2": float((control - candidate)[:, :, 1].mean()),
        "shape_mse_reduction_degC2": float((control - candidate)[:, :, 2].mean()),
    }
    if names is not None:
        result["by_station_panel_gain_degC"] = dict(
            zip(names, per_site.T.tolist(), strict=True)
        )
    if n > 1:
        keep = np.array([np.delete(np.arange(n), i) for i in range(n)])
        omitted = gain(control, candidate, keep).mean(0)
        result["leave_one_station_out_range_degC"] = [
            float(omitted.min()),
            float(omitted.max()),
        ]
    return result


def range_increased(public, keys):
    rows = json.loads((public / "assets/validation.json").read_text())["samples"]
    upper = {r["sample_id"]: r["upper"] for r in rows}

    def span(day):
        return round(max(day) - min(day), 6)

    return np.array([span(upper[k][312:336]) > span(upper[k][144:168]) for k in keys])


def contrast(control, candidate, sites, increased=None):
    """A compares two time windows. B compares two groups at the same sites."""
    if increased is None:
        first, second = "hours_1_to_6", "hours_7_to_24"
        masks = [(slice(None), slice(0, 6)), (slice(None), slice(6, 24))]
        n = len(set(sites))
    else:
        first, second = "range_increased", "range_did_not_increase"
        common = set(sites[increased]) & set(sites[~increased])
        n = len(common)
        keep = np.isin(sites, sorted(common))
        masks = [(keep & group, slice(None)) for group in (increased, ~increased)]
    info = {
        "common_stations": n,
        "episodes": {k: len(sites[m]) for k, (m, _) in zip((first, second), masks)},
    }
    if n < 2:
        return {**info, "status": "insufficient paired stations"}

    sampled = draws(n)
    bootstrap = []
    for label, (mask, hours) in zip((first, second), masks):
        pair = [
            station_errors(x[:, mask, hours], sites[mask]) for x in (control, candidate)
        ]
        panels = gain(*pair, np.arange(n))
        info[label] = {
            "panel_gain_degC": panels.tolist(),
            "mean_gain_degC": float(panels.mean()),
        }
        bootstrap.append(gain(*pair, sampled).mean(0))
    info["first_minus_second_degC"] = (
        info[first]["mean_gain_degC"] - info[second]["mean_gain_degC"]
    )
    info["paired_site_interval_degC"] = interval(bootstrap[0] - bootstrap[1])
    return info


def compare(public, control, candidate, starter=None):
    node = public.parent.name
    x, sites, keys = episodes(public, control)
    y, _, _ = episodes(public, candidate)
    names = sorted(set(sites))
    a, b = (station_errors(z, sites) for z in (x, y))
    result = paired(a, b, names)
    if node == "node_a":
        result["early_vs_late"] = contrast(x, y, sites)
    elif node == "node_b":
        result["forcing"] = contrast(x, y, sites, range_increased(public, keys))
    if starter is not None:
        if node != "node_c":
            raise ValueError("--starter is for the three-way comparison in C")
        s = load_errors(public, starter)
        result = {
            "starter_to_shallow": paired(s, a, names),
            "starter_to_both": paired(s, b, names),
            "shallow_to_both": result,
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("node", choices=list("abc"))
    parser.add_argument("control", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument(
        "--starter", type=Path, help="C only. Supply S with positional files U and D."
    )
    args = parser.parse_args()
    public = Path(__file__).resolve().parent / "tasks" / f"node_{args.node}" / "public"
    print(
        json.dumps(
            compare(public, args.control, args.candidate, args.starter),
            indent=2,
            allow_nan=False,
        )
    )
