# When 90% means 77%

The score generator overstates its confidence at both ends. On the calibration sample, the block containing 0.90 has 167 positive outcomes in 216 trials. A forecast of 0.90 maps to 0.7731.

![Two reliability diagrams showing observed frequencies against predicted probabilities on 1800 separate trials](examples/reliability.svg)

Dots summarize occupied bins in a separate synthetic test sample. The dashed line marks perfect agreement. Larger dots indicate more observations. The bars show 95% Wilson intervals for observed fractions, assuming independent trials. They omit uncertainty from estimating the calibration curve itself.

~~~sh
python3 -m calibration fit examples/tune.csv curve.json
python3 -m calibration map curve.json 0.1 0.6 0.9
python3 -m calibration audit curve.json examples/later.csv --plot holdout.svg
~~~

Python 3.10+ and the standard library. The fit command requires a new file. Audit writes the diagnostics to stdout as JSON.

### Reading the report

On the second draw the Brier score falls from 0.2158 to 0.2008. Expected calibration error falls from 0.1161 to 0.0385 at ten equal-width bins. Change --bins to see how much the latter depends on grouping. Fitting on the same labels used for the audit would give an optimistic result. Calibration can hurt on a different population.

### Data and algorithm

Use CSV with score,label or score,label,count. Count is a positive integer frequency, equivalent to repeating a row. Scores in the audit are probabilities in [0,1]. Fitting and mapping also accept arbitrary finite decision scores.

The fitter aggregates ties, then merges neighboring blocks whose observed rates would be flat or decreasing. A stack keeps the merging pass linear after sorting. Stored JSON includes each block's minimum and maximum scores and the exact event counts. Mapping uses a right-continuous step function. Outside the observed range it uses the nearest endpoint and flags extrapolation.

Run `python3 examples/forecast.py` to recreate the two draws and `python3 -m unittest` to check frequency equivalence, endpoints and the held-out report. For an in-memory callable use `from isotonic import fit` and pass pairs of scores and outcomes.
