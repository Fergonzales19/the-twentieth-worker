"""Build the English working paper from its replication tables."""
import argparse
from pathlib import Path
import subprocess
import sys

from appendix import add_appendix
from typeset import Manuscript
from quarterly_section import eea_section, placebo_section, read_eea, exact


def select(rows, **criteria):
    return [row for row in rows if all(row[k] == str(v) for k, v in criteria.items())]


def number(row, key, digits=1):
    return f"{float(row[key]):,.{digits}f}".replace("-", "−")


def main(results, out):
    out.mkdir(parents=True, exist_ok=True)
    art = out / "artwork"
    subprocess.run([sys.executable, str(Path(__file__).with_name("figures.py")),
                    "--results", str(results), "--out", str(art)], check=True)
    p = Manuscript(results)

    def row(name, **criteria):
        match, = select(p.rows(name), **criteria)
        return match

    benchmark = row("administrative_benchmark_2016", year=2016)
    quartic = row("mass_benchmark_2019", spec="published_quartic")
    mass = p.rows("mass_balance_2019")
    base, alt = [next(r for r in mass if r["spec"] == spec) for spec in ("main", "linear")]
    def approach(year, quantity="any"):
        return row("shares", year=year, pair="approach", domain="all", outcome="fee", quantity=quantity)
    fee, fee_count = approach(2019), approach(2019, "count")
    def density(year, spec="main", window="17-20"):
        return row("dens", year=year, window=window, spec=spec)
    def pc(value): return f"{float(value):.0f}%"
    baseline_waves = select(p.rows("dens"), spec="main", window="17-20")
    positive = sum(float(r["pct"]) > 0 for r in baseline_waves)
    significant = sum(float(r["low"]) > 0 for r in baseline_waves)
    assert (positive, significant) == (5, 4)
    total = sum(int(r["usable"]) for r in p.rows("audit"))
    exact14 = row("exact_twenty", year=2014)
    deleted = row("deletions", removed="both")
    curve = row("fee_curve", year=2019, spec="main")
    cells = select(p.rows("fitted_cells"), spec="2019_main")
    counts = {int(r["k"]): r for r in cells}
    comp14 = row("shares", year=2014, pair="figure", outcome="fee", domain="all", quantity="any")
    comparison = row("locations", year=2019, contrast="relative")

    payroll = exact(read_eea("crecimiento_19_superiores"), domain="all", baseline="16-18", weighted="TRUE", adjustment="none",outcome="growth")
    p.title("The Twentieth Worker", "Payroll Bunching and Workforce Composition in Peru",
            "Fernando Jhair Gonzales Tinoco", "Working paper, version 1.1 · November 2026")
    p.abstract(
        "In Peru, employers must form a safety committee at twenty workers and share profits above twenty. "
        "In 2026, the OECD recommended redesigning profit sharing to avoid the jump at that size. "
        "I study how firms are distributed around this threshold using five rounds of the National Enterprise Survey (2014-2019). "
        "In every round there are more firms with 17-20 salaried workers than neighboring sizes predict. "
        f"In 2019 there were {float(base['observed_ratio']):.1f} firms at 17-20 for each firm at 21-24, against {float(base['fitted_ratio']):.1f} to {float(quartic['fitted_ratio']):.1f} under three alternative trends. "
        "In 2016, tax records show a smaller estimated excess at 17-19 workers than the survey does at those same sizes. "
        "Fee-based work shows no consistent rise as firms approach twenty. "
        f"In 2019 the share of firms using it differs by {float(fee['gap']):.1f} percentage points from firms with 13-16 workers (95 percent interval {float(fee['low']):.1f} to {float(fee['high']):.1f}). "
        f"In quarterly data, firms at nineteen workers grow about as often as firms at 16-18, a difference of {float(payroll['gap_pp']):.1f} points ({float(payroll['lo95']):.1f} to {float(payroll['hi95']):.1f}). "
        "The size distribution does not reveal how many jobs were forgone.",
        "Firm size, labor regulation, bunching, fee-based work, Peru", "J23, J38, L25")
    p.page()
    p.h1("1   Introduction")
    p.para("In Peru, a firm with nineteen employees faces two thresholds in close succession. A twentieth employee brings new workplace safety obligations. Above twenty, covered employers must also share profits. A concentration of firms at nineteen could reflect an employer delaying a hire, assigning the work to an independent contractor, or reporting a smaller payroll. Each explanation has a different implication for what changing the law would do to employment.")
    p.para("The concentration of employers around this threshold is well documented. Dabla-Norris et al. (2018) showed it in the 2014 National Enterprise Survey and in administrative records, and examined the role of non-salaried workers. The IMF (2024) found a break in a separate survey of formal firms. Patel and Murillo (2026) estimate the excess in 2016 tax records and study how inspections affect the incentive to cross twenty. This evidence has entered policy discussions about how profit sharing affects employment and firm growth (World Bank 2025). Evaluating such a reform requires knowing which hiring decisions lie behind the break. The count of firms at nineteen alone cannot distinguish a job that went unfilled from work performed under another contract.")
    p.para(f"I use five rounds of Peru’s Encuesta Nacional de Empresas (ENE) to examine two implications of the proposed explanations. If firms that would have employed 21–24 salaried workers stop at 17–20, the excess below should have a counterpart above. If employers use service contracts to avoid adding people to payroll, fee-based work might become more prevalent or more intensive as firms approach twenty. Ñopo (2021, fig. 6) estimates that one in four informal workers in Peru worked for a formal firm. The ENE records employers’ use of fee contracts, but individual workers’ social insurance coverage is unobserved. Across the five rounds it provides {total:,} usable firm-year observations.")
    p.para(f"A comparison with published tax records provides an independent benchmark. At 17–19 workers in 2016, Patel and Murillo’s specification gives {number(benchmark,'sunat_pct',0)}% excess in SUNAT and {number(benchmark,'pct',0)}% in the ENE. The survey interval includes the tax estimate and zero. Applied to the 2019 ENE, their trend finds only {pc(quartic['fraction'])} as many firms missing at 21–24 as there are extra firms at 17–20. Two commonly used trends give {pc(base['fraction'])} and {pc(alt['fraction'])}. All three find a steeper decline through twenty than neighboring sizes predict. The 2019 difference in fee-based work between firms at 17–20 and 13–16 is {number(fee,'gap')} percentage points, with an interval spanning meaningful differences in either direction.")
    p.para("Regulatory thresholds can shape firm size (Garicano, Lelarge, and Van Reenen 2016; Kleven 2016), although steep declines also arise without them (Hsieh and Olken 2014). Viollaz (2018) studies enforcement in Peru. Drawing on Schivardi and Torrini (2008), I use a separate quarterly survey for 2019 to ask whether employers at nineteen are less likely to grow.")
    p.page()
    p.h1("2   Institutions and data")
    p.para("At twenty workers, employers must form a joint safety committee and adopt written safety rules. Below twenty, workers elect a supervisor (Law 29783, arts. 29, 30 and 34). Both duties began at twenty-five before 2011 (D.S. 009-2005-TR, arts. 18 and 24). A company union requires twenty members. At a firm of twenty, all must join to form one. Smaller workforces may elect two delegates (D.S. 010-2003-TR, arts. 14–15).")
    p.para("Profit sharing applies above twenty. The employer averages its twelve monthly maximum counts of direct employees and rounds halves up. The payout depends on taxable income after eligible prior losses (D. Leg. 892, arts. 2 and 4, and D.S. 009-98-TR, art. 2). The ENE records average employment by category, so identical survey counts can imply different obligations.")
    p.para("The SENATI training levy also applies above twenty, based on the previous year’s average employment in covered industrial, installation, repair or maintenance activities. It charges 0.75% of covered payroll (Law 26272, arts. 11–13, and Jaramillo and Sparrow 2014, table 11). In manufacturing, the 10% profit share equals this levy when distributable taxable income is 7.5% of covered payroll. Either charge could contribute to sectoral differences in bunching.")
    p.para("The five ENE releases cover registered firms in 2014–17 and 2019. Salaried employment includes executives and permanent and temporary employees and manual workers. I require positive weights, complete integer counts of zero or more and consistent personnel totals. Separate items record direct fee-based workers and personnel supplied by intermediaries. People employed by a supplier to perform an entire task can fall outside both measures.")
    sample = []
    for a in p.rows("wave_coverage"):
        h = row("headcounts", year=a["year"])
        sample.append([a["year"], a["edition"], a["sales_floor_uit"], number(a,"design_sample",0),
                       number(a,"rows",0), number(a,"usable",0), number(h,"below_n",0), number(h,"above_n",0)])
    p.table("Table 1. Sample coverage and observations near the threshold",
            ["Year","Release","Floor\n(UIT)","Selected","Public file","Usable","17–20","21–24"],
            sample,[.72,.76,.85,1.08,1.1,.98,.77,.77],
            "Unweighted firm counts. Year refers to employment. UIT denotes the Peruvian tax unit. Selected is the design sample. For the 2018 release (employment in 2017), the ENE technical sheet, §7.4, gives 14,441 selected firms. The public file independently contains 14,441 rows, of which 11,904 pass personnel checks. The final columns use those checks in all waves. Sources: INEI and PRODUCE.")

    p.page()
    p.h1("3   Empirical strategy")
    p.para("I estimate the expected number of firms at each reported payroll size from observations outside the neighborhood of twenty. For each survey year I first sum firm weights at each integer size. I then fit a quasi-Poisson regression to these counts for sizes 8–16 and 25–35. Omitting the entire 17–24 window lets the data on both sides of it determine the reference distribution.")
    p.para("In the baseline, log expected counts are linear in log headcount. An alternative specification uses headcount in levels. Both include indicators for multiples of five and ten, allowing the fitted count to rise or fall at round numbers. For 2019 I also use the quartic in log firm counts chosen by Patel and Murillo (2026, appendix B.2) through placebo tests in SUNAT data. I keep their degree, round-number controls and fit range (8–32) fixed and estimate the coefficients on the ENE. All three trends omit 17–24.")
    p.para("Let L and H denote the survey-weighted counts of firms at 17–20 and 21–24. Let L₀ and H₀ denote the corresponding fitted counts. Two statistics use the same four quantities but answer different questions.")
    p.equation("Relative concentration     R = (L / H) / (L₀ / H₀)")
    p.equation("Shortfall as a share of excess     M = (H₀ − H) / (L − L₀)")
    p.para("R is a measure of the steepness of the local decline. A value of two means that the observed ratio of lower- to upper-window counts is twice what the trend predicts. M addresses a stronger claim. If every excess firm in the lower window would otherwise have been in the upper window, and the trend recovers the undistorted counts, M should equal one. Even if the two masses balance, the counts do not identify which firms moved.")
    p.para("For workforce composition, the primary comparison is the weighted share of firms using any fee-based worker at 17–20 minus the share at 13–16. Both groups lie on the lower side of the reported profit-sharing boundary. I also compare mean numbers of fee-based workers and estimate expected prevalence from a logit specification fitted outside 17–24. The latter comparison adjusts for the size gradient by averaging predictions over the observed mix of headcounts at 17–20.")
    p.para("Pointwise 95% intervals linearize the statistics at the firm level, accounting for the fitted reference curve when applicable. The variance uses a with-replacement approximation with firm contributions centered within two-digit industries. These intervals condition on the specified trend. Cross-wave tests separately consider independent samples and conservative bounds for unknown overlap. Appendices A–E report estimates using alternative reference sizes, survey weights and comparison windows.")

    p.page()
    p.h1("4   Payroll concentration")
    p.para(f"Figure 1 shows how a drop from nineteen to twenty can coexist with an excess of firms at twenty itself. The 2019 survey represents {number(counts[19],'counts',0)} employers at nineteen salaried workers, {number(counts[20],'counts',0)} at twenty, and {number(counts[21],'counts',0)} at twenty-one. Even the middle bar is above the baseline prediction of {number(counts[20],'pred',0)}. A respondent who reports nineteen in place of twenty moves between two bars in the lower window. That substitution alone leaves the number of firms at 17–20 unchanged.")
    p.figure("Figure 1. The distribution of reported payroll size in 2019", art/"figure_1.png",
             "Bars count firms using ENE survey weights. All three trends allow for round-number reporting and omit sizes 17–24. The two quasi-Poisson trends fit sizes 8–35. The published quartic fits sizes 8–32. Source: author’s calculations from the ENE.")
    p.para(f"Across the two windows, the ENE represents {number(base,'observed_low',0)} firms with 17–20 salaried workers and {number(base,'observed_high',0)} with 21–24. Their ratio is {number(base,'observed_ratio',2)}. The two quasi-Poisson trends predict ratios of {number(base,'fitted_ratio',2)} and {number(alt,'fitted_ratio',2)}, putting the relative concentration at {number(base,'relative',2)} and {number(alt,'relative',2)}. Both conditional 95% intervals lie above one (Table 2).")
    p.para("The distinction between steepness and levels matters here. A trend that predicts more firms in both windows can preserve much the same slope through twenty. At the same time, it leaves fewer excess firms below the cutoff and more missing firms above it. The balance of excess and missing firms can therefore shift substantially even when the two curves predict similar ratios between windows.")

    p.page()
    p.table("Table 2. Relative concentration and the implied shortfall in 2019",
            ["Quantity","Log headcount","Headcount in levels","Patel–Murillo quartic"],
            [[label, *[number(r,k,n) for r in (base,alt,quartic)]] for label,k,n in [
                ("Fitted firms at 17–20","fitted_low",0),("Fitted firms at 21–24","fitted_high",0),
                ("Fitted lower-to-upper ratio","fitted_ratio",2),("Observed ratio / fitted ratio","relative",2)]]
            + [["95% interval for relative concentration",
                *[f"[{number(r,'ci_low',2)}, {number(r,'ci_high',2)}]" for r in (base,alt,quartic)]]]
            + [[label,*[number(r,k,0) for r in (base,alt,quartic)]] for label,k in [
                ("Excess firms at 17–20","excess"),("Missing firms at 21–24","shortfall")]]
            + [["Shortfall / excess",*[number(r,"fraction",2) + "%" for r in (base,alt,quartic)]]],
            [2.66,1.18,1.23,1.43],
            "All columns use the same ENE observations. The first two fit sizes 8–35, the third 8–32. All omit 17–24. The final row divides unrounded count differences. Intervals condition on the indicated trend. The quartic supplies the fitted counts for this paper’s windows. Patel and Murillo’s own excess statistic uses 17–19 (Table 3).")
    p.para(f"The quartic predicts {number(quartic,'fitted_high',0)} firms at 21–24, close to the observed {number(quartic,'observed_high',0)}. It leaves {number(quartic,'shortfall',0)} missing above for {number(quartic,'excess',0)} extra below. Sampling uncertainty is substantial: the excess minus the shortfall is {number(quartic,'net',0)} firms (95% interval [{number(quartic,'net_low',0)}, {number(quartic,'net_high',0)}]), so even this specification admits equal masses. The three fits agree on the steep decline through twenty. The estimated number missing at 21–24 ranges from 37 to 2,058 firms in the same survey.")
    p.h2("4.1   Recurrence across survey years")
    p.para(f"The excess at 17–20 is positive in each year under the baseline, with pointwise intervals excluding zero in four (Figure 2A). The least conclusive year is 2017: an excess of {number(density(2017),'pct')}% under the baseline becomes a shortfall of {number({'v':-float(density(2017,'linear')['pct'])},'v')}% under the alternative. In 2019, even omitting firms reporting exactly twenty leaves a {number(density(2019,'omit20','17-19'),'pct',0)}% excess at 17–19. Appendix A also compares twenty with another round number, thirty, using the same reference trend around both.")
    p.para(f"Sales floors and coverage vary across waves. In the 2014 reference year, the {number(row('wave_coverage',year=2014),'design_sample',0)} firms in the survey design and the {number(row('wave_coverage',year=2014),'rows',0)} in the public file describe successive stages of the same survey. For 2017, the personnel checks exclude {int(row('audit',year=2017)['rows'])-int(row('audit',year=2017)['usable']):,} observations. I report annual estimates separately and repeat the comparisons above 150 UIT. Only in 2015 does the baseline interval for the 21–24 shortfall exclude zero.")
    p.para(f"The 2014 estimate is particularly sensitive to survey weights. Omitting the two most influential firms, both with nineteen salaried workers, takes the lower-window excess from {number(density(2014),'pct',0)}% to {number(deleted,'pct',0)}%. I retain both respondents. Their influence limits how precisely the first wave measures the size of the break. The baseline excess remains positive in each of the four later surveys.")

    p.page()
    p.h2("4.2   A common benchmark for survey and tax records")
    p.para("Patel and Murillo (2026, appendix B.2) measure the concentration using 2016 SUNAT tax records covering 330,830 firms. They use SUNAFIL records separately to study inspections. I apply their published specification to the ENE for the same employment year. This aligns the year, sizes and fitted trend across sources. The tax records use reported employees, while the ENE counts salaried workers in its survey population. The authors selected their specification by minimizing the largest absolute placebo estimate at seven other sizes.")
    p.table("Table 3. Excess firms at 17–19 workers in 2016",
            ["Source", "Excess in units of one fitted size", "Excess over fitted count, 17–19"],
            [["SUNAT tax records", number(benchmark, "sunat_b", 2), number(benchmark, "sunat_pct") + "%"],
             ["ENE survey", number(benchmark, "b", 2), number(benchmark, "pct") + "%"]],
            [1.8, 2.15, 2.55],
            f"The published SUNAT estimate has a bootstrap standard error of {number(benchmark,'sunat_se_b',2)} in single-size units. The ENE estimate has a pointwise 95% interval of [{number(benchmark,'low')}%, {number(benchmark,'high')}%], using the firm-level variance in Section 3. The fitted trend is a fourth-degree polynomial in headcount for log firm counts over sizes 8–32, excluding 17–24. Separate indicators capture rounding at multiples of ten and other multiples of five. Dividing excess in single-size units by three gives the proportional excess over the combined fitted count at sizes 17, 18 and 19. Sources: Patel and Murillo (2026) and author’s calculations from the ENE.")

    p.para(f"Among the {number(benchmark,'respondents',0)} ENE respondents with 17–19 salaried workers, survey weights imply {number(benchmark,'observed',0)} firms, compared with {number(benchmark,'expected',0)} expected under the fitted trend. The ENE interval includes both zero and the SUNAT point estimate. The ENE’s sales floor and the different employee definitions prevent us from attributing the gap between these estimates to underreporting (see Ñopo 2021, pp. 42–44, on coverage across sources).")
    p.para("The administrative result narrows the reporting explanation. Some concentration exists even when firms are counted outside the ENE. The tax records still measure reported employment, so neither source establishes how many additional people actually worked for these firms.")
    p.para("Enforcement also changes the incentive to cross. In Patel and Murillo’s model, crossing twenty under the prevailing inspection regime raises the expected penalty by about 0.3% of profit. Under perfect enforcement, the increase reaches 26% of the profit of a firm at nineteen. These are model comparisons. A regional correlation between inspections and bunching would be harder to interpret because worker complaints help determine which employers are inspected.")
    p.page()
    p.h1("5   Workforce composition")
    p.para(f"Fee-based work is common before employers reach twenty. In 2019, {number(fee,'left')}% of firms with 13–16 salaried workers already used it, compared with {number(fee,'right')}% at 17–20. The difference is {number(fee,'gap')} percentage points (95% interval [{number(fee,'low')}, {number(fee,'high')}]). Figure 2B shows that the annual differences change sign. Each interval includes zero. In contrast, the baseline count estimates in Figure 2A are positive in every wave.")
    p.figure("Figure 2. Payroll concentration and fee-based work across survey years", art/"figure_2.png",
             "Panel A gives the excess at 17–20 as a percentage of the baseline fitted count. Panel B gives the share using fee-based workers at 17–20 minus the share at 13–16, in percentage points. Horizontal lines are pointwise 95% intervals. The panels have different units and scales. Source: author’s calculations from the ENE.")
    p.para(f"An employer that already hires one contractor can hire another without changing its answer to the prevalence question. In 2019 the difference in mean numbers of fee-based workers is {number(fee_count,'gap',2)} per firm (95% interval [{number(fee_count,'low',2)}, {number(fee_count,'high',2)}]). Accounting for the ordinary size gradient also changes little that year. At 17–20 the observed share using fee-based workers exceeds its fitted value by {number(curve,'gap_pp')} percentage points.")
    p.para(f"A small average gap can conceal a substantial response among the firms whose payroll size responds to the rules. Under the baseline trend, even assigning the entire estimated excess to such firms would make them only {100*float(row('dilution',year=2019,spec='main')['assumed_share']):.0f}% of the observed lower window. Under explicit assumptions about the remaining firms, the observed interval would be consistent with large changes for this subset. Appendix C gives the arithmetic.")

    p.page()
    p.h2("5.1   Revisiting the 2014 evidence")
    p.para(f"Dabla-Norris et al. (2018) also examined a broader measure of non-salaried personnel. In the public-file reconstruction, the weighted median at exactly twenty salaried workers is {exact14['median']} non-salaried workers. One firm carries {number(exact14,'max_weight_share')}% of the weight at that headcount. Omitting it lowers the median to {exact14['delete_largest']}. The influential respondent at twenty is distinct from the two firms at nineteen that affect the count distribution. The public files do not identify the firms in the earlier study’s figure.")
    p.para(f"The original figure also motivates a second comparison, 20–23 against 16–19. For the narrower fee-based category, the 2014 difference in prevalence is {number(comp14,'gap')} percentage points (unadjusted p = {number(comp14,'p',3)}). Each later difference is smaller and its interval includes zero. That contrast crosses the headcount boundary. The primary comparison in Figure 2B asks whether fee-based work is more common among employers approaching it. The two comparisons can yield different answers in the same survey.")
    ag = row("intermediation", year=2019, outcome="intermediary", quantity="any")
    ag16 = row("intermediation", year=2016, outcome="intermediary", quantity="any")
    both = row("intermediation", year=2019, outcome="fee_or_intermediary", quantity="any")
    p.h2("5.2   Workers supplied by other firms")
    p.para("Contract duration and the identity of the employer are separate choices. Jaramillo, Almonacid and de la Flor (2019) find that Peru’s dismissal reform shifted hiring toward fixed-term contracts. A directly hired fixed-term employee still counts toward profit sharing while employed. Under a genuine outsourcing arrangement, the supplier employs and directs its own workers (Law 29245, art. 2). A cleaning company, for example, can hire a worker whose services benefit its client without changing the client’s salaried headcount. The fee-based item measures direct arrangements with individuals. A separate ENE item counts personnel supplied by labor intermediaries, including employment-service firms and worker cooperatives. In 2021 SUNAFIL introduced a tool for clients to check whether providers had registered their workers on their own payrolls (Lavado 2022). The ENE does not link the client to those payrolls.")
    p.para(f"In an exploratory extension, I repeat the primary comparison for firms reporting at least one worker supplied by an intermediary (Appendix D). In 2019 the shares are {number(ag,'left')}% at 13–16 and {number(ag,'right')}% at 17–20. Counting either fee-based or intermediary workers gives {number(both,'left')}% and {number(both,'right')}%, respectively. The largest annual gap in intermediary use occurs in 2016: {number(ag16,'gap')} percentage points, with a pointwise 95% interval of [{number(ag16,'low')}, {number(ag16,'high')}]. Only {ag16['positive_left']} and {ag16['positive_right']} respondents in the two groups report any such workers that year. After Holm adjustment across all twenty Appendix D comparisons, no difference clears the five-percent threshold.")
    p.page()
    eea_section(p)
    p.page()
    p.h1("6   Discussion and conclusion")
    p.para("A firm could delay hiring, engage a contractor, or split into legal entities. Yamada, Lavado, and Rivera (2023) associate news of a proposed labor law with lower formal employment in Lima and Callao. Onji (2009) documents firm splitting around a Japanese tax threshold. The ENE cannot link affiliates. Adjustment frictions can spread bunching across sizes (Kleven and Waseem 2013). Annual averages can also obscure a pause in hiring.")
    p.para("Strategic reporting offers a related interpretation. Respondents could avoid the number twenty, but shifting a response from twenty to nineteen cannot by itself explain an excess over the entire 17–20 interval. In 2019 the count falls from nineteen to twenty both when an accountant responds and when another employee or representative responds. Dabla-Norris et al. also find a less pronounced concentration in tax records, using a broader employment concept. These observations limit explanations specific to the survey. They are consistent with reporting choices already reflected in the firm’s administrative records.")
    p.para("A first fee payment could fund a new service or replace a payroll job. Linked records could distinguish new providers, hires and separations. Inferring substitution would also require a credible comparison for what the employer would otherwise have done. Realized taxable losses are an imperfect guide to the profits anticipated when the hiring decision was made.")

    p.para(f"In 2019, for every hundred excess firms at 17–20, the three trends imply {round(float(quartic['fraction']))}, {round(float(base['fraction']))}, or {round(float(alt['fraction']))} missing at 21–24. All three estimates come from the same firms. The shortfall can therefore account for almost none of the excess or for all of it. The contracting measures offer little independent support for a common response across survey years, and neither captures a firm’s decision to outsource an entire task.")
    p.para("In 2011 Peru moved the general safety thresholds from twenty-five to twenty. Monthly payrolls could show whether crossings from nineteen became less common and those from twenty-four more common, relative to neighboring sizes. Jaramillo, Lavado, and Medina (2022) find a broader rise in formal employment in small firms from 2012. It leaves the direction of either local transition open. During the study period the small-firm regime originally capped headcount at 100 and sales at 1,700 UIT. The 2013 sales-based definition preserved the previous eligibility rules for pre-existing firms (Law 30056, art. 11 and third transitional provision). Neither definition placed a boundary at twenty or twenty-five. Testing for opposite changes requires local pre-trends and harmonized payroll counts across the 2011 reporting transition (SUNAT 2011). Worker-level records could distinguish hiring, separation and movements onto payroll (Jaramillo and Campos 2020).")
    p.page()
    p.h1("References")
    for text, url in REFERENCES:
        if text.startswith("Onji,"):
            p.page()
            p.h2("References (continued)")
        p.reference(text,url)
    p.page()
    add_appendix(p)
    p.page()
    p.h1("Appendix D. Personnel supplied by labor intermediaries")
    p.para("This exploratory check retains the main sample, weights, and payroll-size windows. A firm uses intermediary labor when it reports a positive count on the separate personnel item for employment-service companies and worker cooperatives. A second outcome records a positive count of either fee-based or intermediary workers. A firm can report both. Other questions cover different outcomes. The 2019 accounts ask about spending on contracted production and contractor services, and the 2018 hiring module asks about outsourcing in response to difficult vacancies. Neither gives a general headcount of people employed by suppliers. In each contrast the difference is the weighted outcome at 17–20 minus the outcome at 13–16.")
    records = p.rows("intermediation")
    def found(year, outcome, quantity):
        result, = select(records, year=year, outcome=outcome, quantity=quantity)
        return result
    def interval(r, n=1):
        return f"[{number(r,'low',n)}, {number(r,'high',n)}]"
    yrs = sorted({int(r['year']) for r in records})
    drows, dmeans = [], []
    for yr in yrs:
        a = found(yr,"intermediary","any")
        u = found(yr,"fee_or_intermediary","any")
        drows.append([str(yr),number(a,'left'),number(a,'right'),number(a,'gap'),interval(a),number(u,'gap'),interval(u)])
        a = found(yr,"intermediary","count")
        u = found(yr,"fee_or_intermediary","count")
        dmeans.append([str(yr),number(a,'gap',2),interval(a,2),number(u,'gap',2),interval(u,2)])
    p.table("Table D1. Use of intermediary workers or either observed arrangement",
            ["Year","Agency at\n13–16 (%)","Agency at\n17–20 (%)","Agency\ngap","95% CI","Either\ngap","95% CI"],drows,
            [.64,1,1,.8,1.5,.8,1.5],
            "Agency denotes intermediary personnel. Either denotes the presence of fee-based or intermediary workers. Gaps and intervals are in percentage points. Levels for the narrower fee-based outcome appear in the underlying tables. Source: ENE.")
    p.table("Table D2. Differences in mean numbers of workers per firm",
            ["Year","Intermediary","95% CI","Fee-based + intermediary","95% CI"],dmeans,[.6,1.05,1.36,1.85,1.34],
            "The last two columns use the sum of reported people in the two categories. Intervals are pointwise and use the same firm-level variance approximation as Figure 2. A blank response is never recoded to zero.")
    u17=found(2017,"fee_or_intermediary","count")
    p.para(f"Tables D1 and D2 report pointwise 95% intervals. Holm adjustment across all twenty tests (two outcomes × two measures × five years) gives a minimum adjusted p of {min(float(r['p_holm_appendix']) for r in p.rows('intermediation')):.3f}. For the 2017 combined mean, p rises from {number(u17,'p',3)} to {number(u17,'p_holm_appendix',3)}. For intermediary prevalence in 2016 it rises from {number(ag16,'p',3)} to {number(ag16,'p_holm_appendix',3)}. Adjusting only across years within each measure gives {number(u17,'p_holm',3)} and {number(ag16,'p_holm',3)}, respectively. The replication tables report both adjustments for every contrast.")
    p.page()
    placebo_section(p)
    p.save(out / "The_Twentieth_Worker.docx")


REFERENCES = [
    ("Dabla-Norris, E., L. Jaramillo Mayor, F. Lima, and A. Sollaci. 2018. “Size Dependent Policies, Informality and Misallocation.” IMF Working Paper 18/179.", "https://doi.org/10.5089/9781484372340.001"),
    ("Garicano, L., C. Lelarge, and J. Van Reenen. 2016. “Firm Size Distortions and the Productivity Distribution: Evidence from France.” American Economic Review 106 (11): 3439–3479.", "https://doi.org/10.1257/aer.20130232"),
    ("Hsieh, C.-T., and B. A. Olken. 2014. “The Missing ‘Missing Middle’.” Journal of Economic Perspectives 28 (3): 89–108.", "https://doi.org/10.1257/jep.28.3.89"),
    ("Instituto Nacional de Estadística e Informática (INEI). Perú: La victimización en las empresas, 2015, p. 21. Lima.", "https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1414/libro.pdf"),
    ("Instituto Nacional de Estadística e Informática (INEI). Instrucciones de la Encuesta Nacional de Empresas 2019, questions 301A and 805.", "https://www.inei.gob.pe/media/ene/Instrucciones_ENE2019.pdf"),
    ("International Monetary Fund (IMF). 2024. Peru: Selected Issues. Country Report 24/134, chapter 1, figure 4.", "https://www.imf.org/-/media/files/publications/cr/2024/english/1perea2024002.pdf"),
    ("Instituto Nacional de Estadística e Informática (INEI). Encuesta Económica Anual 2020, ejercicio 2019. Public microdata and technical documentation.", "https://www.inei.gob.pe/media/DATOS_ABIERTOS/EEA/FICHA_TECNICA/2020/767-Ficha.pdf"),
    ("Jaramillo, M., J. Almonacid, and L. de la Flor. 2019. Los efectos desprotectores de la protección del empleo. GRADE, Documento de Investigación 92.", "https://grade.org.pe/publicaciones/los-efectos-desprotectores-de-la-proteccion-del-empleo-el-impacto-de-la-reforma-del-contrato-laboral-de-2001/"),
    ("Jaramillo, M., and D. Campos. 2020. La dinámica del mercado laboral peruano: creación y destrucción de empleos y flujos de trabajadores. Lima: GRADE.", "https://grade.org.pe/publicaciones/la-dinamica-del-mercado-laboral-peruano/"),
    ("Jaramillo, M., and B. Sparrow. 2014. Crecimiento y segmentación del empleo en el Perú, 2001–2011. GRADE, Documento de Investigación 72.", "https://grade.org.pe/wp-content/uploads/ddt72.pdf"),
    ("Jaramillo, M. A., P. Lavado, and R. Medina Polar. 2022. Impacto del régimen especial de la pequeña empresa en la informalidad laboral. Consejo Privado de Competitividad, Documento de Trabajo 1.", "https://www.compite.pe/publicacion/documento-de-trabajo-n1-regimen-especial-de-la-pequena-empresa/"),
    ("Kleven, H. J. 2016. “Bunching.” Annual Review of Economics 8: 435–464.", "https://doi.org/10.1146/annurev-economics-080315-015234"),
    ("Kleven, H. J., and M. Waseem. 2013. “Using Notches to Uncover Optimization Frictions and Structural Elasticities: Theory and Evidence from Pakistan.” Quarterly Journal of Economics 128 (2): 669–723.", "https://doi.org/10.1093/qje/qjt004"),
    ("Lavado, P. 2022. ¿Es posible la e-formalización en el Perú? Lima: ILO.", "https://researchrepository.ilo.org/esploro/outputs/report/Es-posible-la-e-formalizaci%C3%B3n-en-el/995271901202676"),
    ("Ministerio de la Producción and INEI. Ficha técnica: Encuesta Nacional de Empresas 2018, sec. 7.4 (Tamaño de la muestra).", "https://www.producempresarial.pe/wp-content/uploads/2024/01/Ficha-Tecnica-ENE-2018.pdf"),
    ("Ministerio de la Producción (PRODUCE) and INEI. Encuesta Nacional de Empresas. Public microdata, questionnaires, and survey documentation for releases 2015–2019.", "https://www.producempresarial.pe/encuestas-empresas/"),
    ("Ñopo, H. 2021. Políticas de protección social y laboral en el Perú. Una espiral de buenas intenciones, malos resultados y peores respuestas. GRADE, Documento de Investigación 115.", "https://www.grade.org.pe/wp-content/uploads/GRADEdi115.pdf"),
    ("OECD. 2026. OECD Tax Policy Reviews: Peru 2026, chapter 4. Paris: OECD Publishing.", "https://doi.org/10.1787/47e6c63e-en"),
    ("Onji, K. 2009. “The Response of Firms to Eligibility Thresholds: Evidence from the Japanese Value-Added Tax.” Journal of Public Economics 93 (5–6): 766–775.", "https://doi.org/10.1016/j.jpubeco.2008.12.003"),
    ("Patel, E., and D. Murillo. 2026. “The Aggregate Effects of Enforcing Labor Regulations.” Columbia University, working paper, sec. 5.4 and appendices B.2 and C.1.", "https://www.eshaanpatel.com/JMP.pdf"),
    ("Peru. 1993. Ley 26272, arts. 11–13. Ley del Servicio Nacional de Adiestramiento en Trabajo Industrial.", "https://leyes.congreso.gob.pe/Documentos/Leyes/26272.pdf"),
    ("Peru. 1996. Decreto Legislativo 892, arts. 2 and 4. Participación de los trabajadores en las utilidades.", "https://www.leyes.congreso.gob.pe/Documentos/DecretosLegislativos/00892.pdf"),
    ("Peru. 1998. Decreto Supremo 009-98-TR, art. 2. Reglamento para la participación de los trabajadores en las utilidades.", "https://www2.congreso.gob.pe/sicr/cendocbib/con4_uibd.nsf/523BCACABE8AAA3005257E26006E58D5/%24FILE/3_DECRETO_SUPREMO_009_06_08_1998.pdf"),
    ("Peru. 2003. Decreto Supremo 010-2003-TR, arts. 14–15. Texto Único Ordenado de la Ley de Relaciones Colectivas de Trabajo.", "https://diariooficial.elperuano.pe/Normas/obtenerDocumento?idNorma=46"),
    ("Peru. 2005. Decreto Supremo 009-2005-TR, arts. 18 and 24. Reglamento de Seguridad y Salud en el Trabajo.", "https://www.urp.edu.pe/pdf/id/21642/n/ds-009-2005-tr.pdf"),
    ("Peru. 2008. Ley 29245, arts. 2–5. Ley que regula los servicios de tercerización.", "https://leyes.congreso.gob.pe/Documentos/Leyes/29245.pdf"),
    ("Peru. 2011. Ley 29783, arts. 29, 30 and 34. Ley de Seguridad y Salud en el Trabajo.", "https://leyes.congreso.gob.pe/Documentos/Leyes/29783.pdf"),
    ("Peru. 2013. Ley 30056, art. 11 and third transitional provision. Requisitos de acogimiento de las micro y pequeñas empresas.", "https://leyes.congreso.gob.pe/Documentos/Leyes/30056.pdf"),
    ("Schivardi, F., and R. Torrini. 2008. “Identifying the Effects of Firing Restrictions through Size-Contingent Differences in Regulation.” Labour Economics 15 (3): 482–511.", "https://doi.org/10.1016/j.labeco.2007.03.003"),
    ("SUNAT. 2011. Resolución de Superintendencia 212-2011/SUNAT. Implementación gradual del PDT Planilla Electrónica–PLAME.", "https://www.sunat.gob.pe/legislacion/superin/2011/212-2011.pdf"),
    ("Viollaz, M. 2018. “Are Labour Inspections Effective When Labour Regulations Vary According to the Size of the Firm? Evidence from Peru.” International Labour Review 157 (2): 213–242.", "https://doi.org/10.1111/ilr.12107"),
    ("World Bank. 2025. Peru: Seizing Opportunities for Growth and Prosperity. Country Economic Memorandum, chapter 2.", "https://www.worldbank.org/en/country/peru/publication/peru-country-economic-memorandum-seizing-opportunities-for-growth-and-prosperity"),
    ("Yamada, G., P. Lavado, and G. Rivera. 2023. “Fear of Labor Rigidities: The Role of Expectations on Employment Growth in Peru.” Latin American Research Review 58 (4): 875–891.", "https://doi.org/10.1017/lar.2023.19"),
]

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    main(args.results.resolve(), args.out.resolve())
