import argparse, csv, json
from pathlib import Path
from isotonic import weighted, Curve
from .diagnostics import compare, figure


def labeled(path):
    with path.open(newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader, None)
        if header not in (["score", "label"], ["score", "label", "count"]):
            raise ValueError("expected score,label[,count]")
        for row in reader:
            if len(row) != len(header):
                raise ValueError("bad row")
            yield float(row[0]), int(row[1]), int(row[2]) if len(row) == 3 else 1


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="action", required=True)
    f = sub.add_parser("fit")
    f.add_argument("sample", type=Path)
    f.add_argument("model", type=Path)
    test = sub.add_parser("audit")
    test.add_argument("model", type=Path)
    test.add_argument("holdout", type=Path)
    test.add_argument("--plot", type=Path)
    test.add_argument("--bins", type=int, default=10)
    q = sub.add_parser("map")
    q.add_argument("model", type=Path)
    q.add_argument("scores", type=float, nargs="+")
    a = p.parse_args()
    try:
        if a.action == "fit":
            if a.model.exists():
                raise ValueError("choose a new model path")
            model = weighted(labeled(a.sample))
            model.save(a.model)
            print(len(model.blocks), "blocks")
        elif a.action == "map":
            m = Curve.read(a.model)
            for x in a.scores:
                print(
                    json.dumps(
                        dict(
                            score=x,
                            probability=m(x),
                            support=m.block(x).count,
                            outside=m.extrapolates(x),
                        )
                    )
                )
        else:
            out = compare(Curve.read(a.model), labeled(a.holdout), a.bins)
            if a.plot:
                if a.plot.suffix != ".svg" or a.plot.resolve() in (
                    a.model.resolve(),
                    a.holdout.resolve(),
                ):
                    raise ValueError("choose separate .svg file")
                a.plot.write_text(figure(out))
            print(json.dumps(out, indent=2))
    except (ValueError, csv.Error, OSError, ArithmeticError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
