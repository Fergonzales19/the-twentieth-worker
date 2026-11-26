"""Tables and text for the 2019 quarterly exercise and the location checks."""
import csv
from pathlib import Path

def read_eea(name):
    path = Path(__file__).parent / "EEA" / "resultados" / (name + ".csv")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def exact(rows, **keys):
    entry, = [r for r in rows if all(r[k] == v for k,v in keys.items())]
    return entry

def fmt(r, key, digits=1):
    return f"{float(r[key]):,.{digits}f}".replace("-", "−")

def eea_section(p):
    growth = [r for r in read_eea("crecimiento_19_superiores") if
              r["domain"]=="all" and r["adjustment"]=="none" and r["weighted"]=="TRUE"]
    def outcome(g, name="growth"):
        return exact(growth,baseline=g,outcome=name)
    low,high = outcome("16-18"),outcome("20-22")
    density = read_eea("densidad")
    relative = [r for r in density if r["sample"]=="origins" and r["band"]=="relative"]
    base = exact(relative,spec="baseline")
    dens_limits = [1+float(r["excess_pct"])/100 for r in relative]
    p.h2("5.3   What happens in the following quarter?")
    p.para("Peru’s Annual Economic Survey (EEA 2020) records average employment in each quarter of 2019. Fourteen enterprise questionnaires in thirteen sectors provide comparable counts for 10,143 firms. I use the same five salaried categories as in the ENE. An interval begins in quarter one, two or three and ends one quarter later. Survey weights apply to each interval, and uncertainty is clustered by firm.")
    p.para(f"In those three starting quarters there were {fmt(base,'observed',2)} times as many firms at 17–20 as at 21–24. This ratio was {min(dens_limits):.2f} to {max(dens_limits):.2f} times its fitted value across the three trends used in Table 2. Thus the quarterly data exhibit the same relative concentration documented with annual employment. Firms can grow from nineteen to twenty while remaining in the lower window.")
    rows = []
    for group in ("16-18","19","20","21","22","20-22"):
        r = low if group=="19" else outcome(group)
        k = "19" if group=="19" else "ref"
        rows.append([group.replace("-","–"),fmt(r,"firms_"+k,0),fmt(r,"intervals_"+k,0),
                     fmt(r,"observed_pct_"+k), "—" if group=="19" else fmt(r,"gap_pp"),
                     "—" if group=="19" else f"[{fmt(r,'lo95')}, {fmt(r,'hi95')}]"])
    p.table("Table 4. Probability of expanding payroll in the following quarter",
            ["Starting size","Firms","Intervals","Growth (%)","19 minus row (pp)","95% interval"],rows,
            [1.08,.73,.75,1,1.52,1.42],
            "Source: INEI, EEA 2020. Growth is a net increase in average salaried headcount. Rates are weighted; sample counts are unweighted. Intervals are pointwise. A firm can start different intervals at different sizes.")
    p.para(f"At nineteen the growth rate was {fmt(low,'observed_pct_19')}%, compared with {fmt(low,'observed_pct_ref')}% at 16–18 and {fmt(high,'observed_pct_ref')}% at 20–22. Both intervals for the pooled comparisons admit a three-point reduction, roughly one-quarter of the 16–18 rate. The individual rates above nineteen vary sharply across adjacent sizes. Each transition follows one employer, but most of the firms in the comparison groups differ.")
    loc0,loc1=outcome("16-18","more_locators_without_growth"),outcome("20-22","more_locators_without_growth")
    tests=read_eea("multiplicidad_crecimiento_locadores")
    t=exact(tests,baseline="20-22",outcome="more_locators_without_growth")
    p.para(f"The share of intervals with more fee-based workers and flat or falling payroll was {fmt(loc1,'observed_pct_19')}% from nineteen, {fmt(loc0,'observed_pct_ref')}% from 16–18 and {fmt(loc1,'observed_pct_ref')}% from 20–22. The last contrast rests on {fmt(loc1,'events_19',0)} events in each group (pointwise p = {fmt(t,'p_pointwise',3)}; Holm p = {fmt(t,'p_holm_both_baselines',3)} across two outcomes and two comparisons). Independent service provision is defined narrowly: the commerce form counts fourth-category providers on site more than 25 hours a week. The survey does not link individual hires or separations to a service contract.")

def placebo_section(p):
    rows=p.rows("placebo_grid")
    p.h1("Appendix E. Comparison with other round numbers")
    p.para("The comparison in Appendix A uses thirty as its reference. This additional check uses thirty and forty. In each ENE wave I fit the baseline trend on sizes 8–52, omitting 17–24, 27–34 and 37–44 simultaneously. At each location I divide the observed ratio between its two adjacent four-size windows by the ratio predicted by the common trend. The table compares that measure at twenty with the same measure at each alternative location.")
    body=[]
    for y in sorted({r["year"] for r in rows}):
        fields=[y]
        for c in ("30","40"):
            r=exact(rows,year=y,center=c)
            fields.extend([fmt(r,"ratio",2),f"[{fmt(r,'low',2)}, {fmt(r,'high',2)}]",fmt(r,"p_holm10",3)])
        body.append(fields)
    p.table("Table E1. Relative concentration at twenty versus thirty and forty",
            ["Year","20 / 30","95% interval","Holm p","20 / 40","95% interval","Holm p"],
            body,[.6,.81,1.3,.77,.81,1.3,.77],
            "Pointwise confidence intervals include the uncertainty in the common fitted trend. Holm p-values adjust jointly for the two reference locations across five years. Source: ENE.")
    a=exact(rows,year="2019",center="30"); b=exact(rows,year="2019",center="40")
    p.para(f"Point estimates favor twenty in all ten comparisons. After adjustment, two differences meet the 5% threshold: twenty versus forty in 2015, and twenty versus thirty in 2019. In 2019 the ratios are {fmt(a,'ratio',2)} and {fmt(b,'ratio',2)} against thirty and forty, respectively. The exercise tests whether the pattern is stronger at twenty than at other round sizes; it cannot attribute the difference to a particular rule.")
