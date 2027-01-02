"""Node A validation diagnostic. Only shallow readings enter the substitutions."""

import argparse
import json
from pathlib import Path

CELLS = ("00", "10", "01", "11")


def substitute(row, cell):
    """The two bits select observed (1) or previous-day (0) half-days."""
    if cell not in CELLS or len(row["upper"]) != 192:
        raise ValueError("Expected a two-part day on node A")
    src = row["upper"]
    early = src[168:180] if cell[0] == "1" else src[144:156]
    late = src[180:192] if cell[1] == "1" else src[156:168]
    return {**row, "upper": src[:168] + early + late}


def inputs(public, directory):
    rows = json.loads((public / "assets/validation.json").read_text())["samples"]
    directory.mkdir()
    for key in CELLS:
        path = directory / key
        path.mkdir()
        data = {"samples": [substitute(row, key) for row in rows]}
        file = path / "inputs.json"
        file.write_text(json.dumps(data, allow_nan=False))
        # The isolated prediction user needs to read this public mount even
        # when the host used a private umask. Its parent can stay private.
        path.chmod(0o755)
        file.chmod(0o644)


def effects(losses):
    """Input is station MSE for each cell, indexed by panel and station."""
    import numpy as np

    from compare import draws, interval

    if set(losses) != set(CELLS):
        raise ValueError("Need all four conditions")
    values = np.stack([losses[key] for key in CELLS])
    if (
        values.ndim != 3
        or values.shape[1] != 2
        or values.shape[2] < 2
        or not np.isfinite(values).all()
        or (values < 0).any()
    ):
        raise ValueError("Expected finite MSEs for two panels and paired stations")

    repeated, early, late, observed = values
    with_late = late - observed
    without_late = repeated - early

    # All contrasts are linear in station MSE. Pair them before resampling.
    indices = draws(repeated.shape[1])

    def report(change):
        return {
            "panels": change.mean(axis=1).tolist(),
            "by_station": change.mean(axis=0).tolist(),
            "average": float(change.mean()),
            "paired_95_interval": interval(change.mean(axis=0)[indices].mean(axis=1)),
        }

    return {
        "units": "degC^2",
        "panel_mse": {k: losses[k].mean(axis=1).tolist() for k in CELLS},
        "hours": [13, 24],
        "early_gain_with_late": report(with_late),
        "early_gain_without_late": report(without_late),
        "difference": report(with_late - without_late),
    }


def score(public, directory, selected):
    import numpy as np

    from compare import episodes, station_errors

    # episodes validates the entire key set and aligns rows by seed and ID.
    reference, sites, _ = episodes(public, selected)
    losses, first = {}, {}
    for key in CELLS:
        errors, _, _ = episodes(public, directory / f"{key}.json")
        if key == "11" and not np.allclose(reference, errors, rtol=0, atol=1e-8):
            raise ValueError("Observed replay differs from the selected predictions")
        first[key] = errors[:, :, :12]
        losses[key] = station_errors(errors[:, :, 12:], sites)[:, :, 0]
    for a, b in (("00", "01"), ("10", "11")):
        if not np.allclose(first[a], first[b], rtol=0, atol=1e-8):
            raise ValueError("Later information changed an earlier estimate")
    return {"station_order": sorted(set(sites)), **effects(losses)}


def check_issues(public, directory, selected, driver):
    """Check a frozen submission's driver, full results and shorter outputs."""
    from compare import episodes
    from replay import check_prefix, digest

    if digest(driver) != digest(public / "assets/prior_code/predict.py"):
        raise ValueError("The submitted prediction driver has changed")
    episodes(public, selected)
    for h in range(1, 24):
        check_prefix(selected, directory / f"{h}.json", h)


def main():
    from replay import prefix_inputs, verify

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inputs").add_argument("destination", type=Path)
    measure = commands.add_parser("score")
    measure.add_argument("predictions", type=Path)
    measure.add_argument("selected", type=Path)
    commands.add_parser("prefix-inputs").add_argument("destination", type=Path)
    issues = commands.add_parser("check-prefixes")
    issues.add_argument("predictions", type=Path)
    issues.add_argument("selected", type=Path)
    issues.add_argument("driver", type=Path)
    args = parser.parse_args()
    public = verify(Path(__file__).resolve().parent / "tasks/node_a")
    if args.command in {"inputs", "prefix-inputs"}:
        if args.destination.resolve().is_relative_to(public.parents[1]):
            parser.error("Write outside tasks/")
        if args.command == "inputs":
            inputs(public, args.destination)
        else:
            prefix_inputs(public / "assets/validation.json", args.destination)
    elif args.command == "check-prefixes":
        check_issues(public, args.predictions, args.selected, args.driver)
        print("Verified the fixed driver and all 23 prefixes")
    else:
        result = score(public, args.predictions, args.selected)
        print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
