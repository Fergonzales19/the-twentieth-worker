"""Supplementary tables for the journal manuscript, from archived R estimates."""


def add_appendix(p):
    def one(rows, **keys):
        matches = [r for r in rows if all(str(r[k]) == str(v) for k, v in keys.items())]
        if len(matches) != 1:
            raise ValueError(f"Expected one row for {keys}, found {len(matches)}")
        return matches[0]

    def number(row, key, digits=1):
        return f"{float(row[key]):.{digits}f}".replace("-", "−")

    def interval(row, low="low", high="high", digits=1):
        return f"[{number(row, low, digits)}, {number(row, high, digits)}]"

    density = p.rows("dens")
    locations = p.rows("locations")
    years = sorted({int(r["year"]) for r in density})

    p.h1("Appendix A. Sensitivity of the payroll distribution")
    p.para(
        "The baseline estimates the expected number of firms at each payroll size from observations "
        "outside 17–24. Table A1 varies the shape of this trend, the sizes used to fit it, the "
        "coverage of the lower window and the firms represented."
    )
    specs = ["main", "linear", "wide", "omit20", "over150", "unweighted"]
    rows = []
    for year in years:
        row = [str(year)]
        for spec in specs:
            window = "17-19" if spec == "omit20" else "17-20"
            row.append(number(one(density, year=year, spec=spec, window=window), "pct"))
        rows.append(row)
    p.table(
        "Table A1. Excess firms in the lower window, percent of the fitted count",
        ["Year", "Baseline", "Linear size", "Fit to 40", "Omit 20", "Sales >150 UIT", "Unweighted"],
        rows, [0.63, 0.90, 1.02, 0.90, 0.87, 1.28, 1.13],
        "The baseline uses log payroll size and estimates separate indicators for multiples of five "
        "and ten. Linear size uses payroll size in levels with the same log link. The omission "
        "column measures excess at 17–19. The sales restriction uses Peruvian tax units (UIT). "
        "Unweighted estimates describe responding firms.",
    )
    p.h2("A comparison at another round number")
    p.para(
        "A joint fit on sizes 8–42, excluding 17–24 and 27–34, provides a common benchmark for "
        "the two locations. Around each dividing line, the statistic compares the observed ratio "
        "of firms in the four lower sizes to the four upper sizes with the ratio predicted by the fit."
    )
    rows = []
    for year in years:
        at20 = one(locations, year=year, contrast="at20")
        at30 = one(locations, year=year, contrast="at30")
        relative = one(locations, year=year, contrast="relative")
        rows.append([str(year), number(at20, "ratio", 2), number(at30, "ratio", 2),
                     number(relative, "ratio", 2), interval(relative, digits=2),
                     number(relative, "p_holm", 3)])
    p.table(
        "Table A2. Relative concentration around twenty and thirty",
        ["Year", "At 20", "At 30", "20 / 30", "95% CI for 20 / 30", "Holm p"],
        rows, [0.71, 0.71, 0.71, 0.81, 1.65, 0.76],
        "The quotient equals one when the two locations have equal relative concentration. "
        "Pointwise intervals include covariance from the joint fit. The p-values adjust for the "
        "five annual tests of the quotient using Holm’s method.",
    )
    y19 = one(locations, year=2019, contrast="relative")
    p.para(
        f"The point estimate is larger at 20 in all five waves. Only the 2019 contrast clears "
        f"the five-percent threshold after adjustment (p = {number(y19, 'p_holm', 3)})."
    )

    p.page()
    p.h1("Appendix B. Influence in the 2014 public file")
    deletions = p.rows("deletions")
    influential = sorted(p.rows("deletion_firms"), key=lambda r: int(r["removal_order"]))
    p.para(
        f"The two firms whose individual removal produces the largest reduction in the 2014 "
        f"excess both report {influential[0]['salaried_workers']} salaried workers. Table B1 "
        "reports their separate and joint influence. Each firm remains in the main estimates."
    )
    rows = []
    for key, label in [("all", "Full sample"), ("first", "Omit firm A"),
                       ("second", "Omit firm B"), ("both", "Omit A and B")]:
        entry = one(deletions, window="17-20", removed=key)
        rows.append([label, number(entry, "pct"), interval(entry)])
    p.table(
        "Table B1. Excess at 17–20 after selected deletions, 2014",
        ["2014 sample", "Estimated excess (%)", "95% CI (%)"],
        rows, [1.25, 1.2, 1.18],
        "Firms A and B were selected using their observed influence. The intervals condition on "
        "the indicated deletions. They serve as sensitivity checks.",
    )
    test = one(p.rows("wave_tests"), year=2014, window="left/right")
    p.para(
        f"With all firms retained, relative concentration at 17–20 compared with 21–24 is "
        f"{number(test, 'ratio', 2)} times the geometric mean of the four later estimates. "
        f"The unadjusted Wald p-value is {number(test, 'p', 3)} under independence across waves "
        f"and {number(test, 'p_unknown_overlap', 3)} under the conservative bound for unknown "
        f"overlap. Under independence, adjusting for the five possible year comparisons gives "
        f"p = {number(test, 'holm', 3)}."
    )
    p.h2("Broader non-salaried employment")
    median = p.rows("median_table")
    exact = p.rows("exact_twenty")
    rows = []
    for year in years:
        grouped = one(median, year=year, level="0.95")
        cell = one(exact, year=year)
        rows.append([str(year), grouped["left"], grouped["right"], cell["median"],
                     number(cell, "max_weight_share"), cell["delete_largest"]])
    p.table(
        "Table B2. Weighted median number of non-salaried workers",
        ["Year", "16–19", "20–23", "Exactly 20", "Largest weight (%)", "After deletion"],
        rows, [0.68, 0.76, 0.76, 1.03, 1.47, 1.25],
        "Non-salaried personnel include fee-based workers, unpaid family workers, trainees and "
        "commission-based workers. Largest weight is the percentage of the weighted exact-20 "
        "cell represented by one respondent. The final column omits that respondent at exactly 20.",
    )
    e14 = one(exact, year=2014)
    p.para(
        f"At exactly 20, one respondent accounts for {number(e14, 'max_weight_share')}% of the "
        f"2014 cell weight. Its omission changes the median from {e14['median']} to "
        f"{e14['delete_largest']}. This respondent is distinct from firms A and B. "
        "The exercise reconstructs the 2014 comparison using the public file."
    )

    p.page()
    p.h1("Appendix C. Fee-based work near twenty")
    p.para(
        "A comparison with firms at 13–16 salaried workers allows for a level difference on the "
        "approach to twenty. A second comparison allows fee-based work to vary with payroll size. "
        "It predicts prevalence at each size from outside 17–24, then averages those predictions "
        "using the observed distribution of firms at 17–20."
    )
    fees = p.rows("fee_curve")
    shares = p.rows("shares")
    rows = []
    for year in years:
        pair = one(shares, year=year, pair="approach", outcome="fee", domain="all", quantity="any")
        trend = one(fees, year=year, spec="main")
        rows.append([str(year), number(pair, "gap"), interval(pair), number(trend, "gap_pp"),
                     interval(trend, "low_pp", "high_pp")])
    p.table(
        "Table C1. Differences in the share using fee-based workers, percentage points",
        ["Year", "Against 13–16", "95% CI", "Against size trend", "95% CI"],
        rows, [0.64, 1.15, 1.24, 1.37, 1.24],
        "Both columns subtract the comparison prevalence from observed prevalence for 17–20 "
        "salaried workers. The fitted log odds depend on log payroll size and indicators for "
        "multiples of five and ten. Confidence intervals are pointwise.",
    )
    wide = one(fees, year=2016, spec="wide")
    p.para(
        f"In 2016 the gap reaches {number(wide, 'gap_pp')} points if the reference range "
        f"extends to 40 employees (unadjusted p = {number(wide, 'p', 3)}). The choice of "
        "reference sizes matters for interpreting individual years."
    )
    p.h2("How much could an average conceal?")
    p.para(
        "Suppose every excess firm would otherwise have had a larger payroll and all other firms "
        "at 17–20 would have used fee-based workers at the rate observed at 13–16. Under those assumptions, "
        "dividing the overall prevalence gap by the excess firms’ share of the observed group "
        "recovers the gap for that hypothetical subset."
    )
    mixes = p.rows("dilution")
    rows = []
    for spec, label in [("main", "Log size"), ("linear", "Linear size")]:
        entry = one(mixes, year=2019, spec=spec)
        rows.append([label, f"{100 * float(entry['assumed_share']):.1f}",
                     number(entry, "gap_pp"), number(entry, "scaled_gap_pp"),
                     interval(entry, "scaled_low_pp", "scaled_high_pp")])
    p.table(
        "Table C2. Illustration for the excess firms, 2019",
        ["Trend", "Assumed share (%)", "Overall gap (pp)", "Scaled gap (pp)", "Scaled 95% CI (pp)"],
        rows, [0.85, 1.26, 1.1, 1.13, 1.59],
        "Share is estimated excess divided by the observed number of firms at 17–20. The final "
        "column divides the endpoints of the overall interval by the assumed share, treating it "
        "as fixed. It omits uncertainty in both the trend and the identity of affected employers.",
    )
