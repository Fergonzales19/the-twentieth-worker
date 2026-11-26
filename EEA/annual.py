"""Extract annual payroll counts reported by enterprises in Peru's EEA 2020.
Usage: python annual.py 2020.zip outdir
Requires extract.py from the quarterly replication, in this directory or on PYTHONPATH.
"""
import argparse
import csv
import math
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from extract import QUARTER_FORMS, PERSONNEL_TABLE, directory, number, read_table, records

ANNUAL_ONLY = re.compile(r"a2019_s(\d+)_f(m)_c05p_1\.csv$", re.IGNORECASE)
M_SECTORS = {"001","003","004","005","007","010","011","013","015","016"}
CATEGORIES_QUARTERLY = (1,6,11,16,21)
ANNUAL_KEYS_QUARTERLY = tuple(k+4 for k in CATEGORIES_QUARTERLY)
ANNUAL_KEYS_M = (1,2,3,4,5)

def operating_months(archive):
    """Section 00, TEXTO2, valid 0–12 months worked by the enterprise during 2019."""
    result = {}
    for path in archive.namelist():
        if not path.lower().endswith('_c00_1.csv'):
            continue
        for record in records(archive,path):
            if int(record['FLAGESTABLECIMIENTO']) != 1 or int(record['NROESTABLEC']) != 0:
                continue
            firm = record['IRUC']
            if firm in result:
                raise ValueError(f'Duplicate operating-month record for {firm}')
            value = number(record['TEXTO2'])
            result[firm] = int(value) if value is not None and value.is_integer() and 0 <= value <= 12 else None
    return result

def main(archive_path, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    seen_firms, seen_forms = set(),set()
    coverage, errors = Counter(), Counter()
    sample = []
    with ZipFile(archive_path) as archive:
        employers = directory(archive)
        months = operating_months(archive)
        for path in archive.namelist():
            basename = Path(path).name
            quarterly = PERSONNEL_TABLE.fullmatch(basename)
            match = quarterly or ANNUAL_ONLY.fullmatch(basename)
            if not match:
                continue
            sector, form = match[1].zfill(3), match[2].upper()
            if (sector, form) in seen_forms:
                raise ValueError(f"Duplicate form {sector}, {form}")
            seen_forms.add((sector, form))
            panels, weights = read_table(archive, path, sector, form)
            keys = ANNUAL_KEYS_QUARTERLY if quarterly else ANNUAL_KEYS_M
            for firm, cells in panels.items():
                if firm in seen_firms:
                    raise ValueError(f"Duplicate enterprise {firm}")
                seen_firms.add(firm)
                general = employers[firm]
                if ((sector, form) != (general['CODSECTOR'], general['CODFORMATO'])
                        or weights[firm] != number(general['FAC_EXP'])):
                    raise ValueError(f"Directory disagreement for {firm}")
                weight = weights[firm]
                annual_counts = [cells.get(k) for k in keys]
                code = int(bool(quarterly))
                coverage[code] += 1
                if weight is None or weight <= 0 or any(v is None for v in annual_counts):
                    errors['invalid_annual_or_weight'] += 1
                    continue
                annual = sum(annual_counts)
                subtotal_categories = list(keys)+([30,31] if quarterly else [6,7])
                subtotal_total = 32 if quarterly else 8
                parts = [cells.get(k) for k in subtotal_categories]
                if any(v is None for v in parts) or sum(parts) != cells.get(subtotal_total):
                    errors['failed_subtotal'] += 1
                    continue
                qmean, sum_rounded_categories, rounded_mean = None, None, None
                positive_quarters, only_q1, same_lone = None, None, None
                if quarterly:
                    groups = [[cells.get(k+t) for t in range(4)] for k in CATEGORIES_QUARTERLY]
                    if all(v is not None for group in groups for v in group):
                        quarterly_sizes = [sum(q) for q in zip(*groups)]
                        qmean = sum(quarterly_sizes)/4
                        positive_quarters = sum(v>0 for v in quarterly_sizes)
                        only_q1 = int(positive_quarters==1 and quarterly_sizes[0]>0)
                        same_lone = int(annual==sum(quarterly_sizes)) if positive_quarters==1 else None
                        rounded_mean = math.floor(qmean+0.5)
                        sum_rounded_categories = sum(math.floor(sum(g)/4+0.5) for g in groups)
                sample.append(dict(firm=firm,sector=sector,form=form,division=general['CIIU'][:2],
                                   weight=weight, salaried=annual,quarterly_form=code,
                                   quarterly_mean_salaried=qmean,rounded_quarterly_mean=rounded_mean,
                                   sum_rounded_category_means=sum_rounded_categories,
                                   positive_quarters=positive_quarters,q1_only=only_q1,
                                   annual_equals_lone_positive=same_lone,operating_months=months.get(firm)))
    expected = QUARTER_FORMS | {(s,"M") for s in M_SECTORS}
    if seen_forms != expected:
        raise ValueError(f"Expected 24 forms, found mismatches {seen_forms^expected}")
    with (outdir / "annual_firms.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=sample[0].keys())
        writer.writeheader()
        writer.writerows(sample)
    print('Original coverage by quarterly flag:',coverage,'invalid:',errors)
    quarter = [r for r in sample if r['quarterly_form'] == 1]
    diff = Counter(r["salaried"] - r["quarterly_mean_salaried"] for r in quarter if r["quarterly_mean_salaried"] is not None)
    print('Annual firms',len(sample),'of which from quarterly forms',len(quarter))
    print('Exact agreement with quarterly mean',diff[0],'; agreement with rounded quarterly mean',sum(r['rounded_quarterly_mean']==r['salaried'] for r in quarter),'; agreement with sum of rounded category means',sum(r['sum_rounded_category_means']==r['salaried'] for r in quarter))
    print('Minimum and maximum (reported annual minus quarterly mean):',min(diff),max(diff))
    for label, subset in [('Q1 only',[r for r in quarter if r['q1_only']==1]),
                          ('One positive quarter',[r for r in quarter if r['positive_quarters']==1])]:
        print(label,len(subset),'firms; reported 12 operating months',
              sum(r['operating_months']==12 for r in subset),'; annual equals positive quarter',
              sum(r['annual_equals_lone_positive']==1 for r in subset))
    with (outdir / 'annual_measure_audit.csv').open('w', newline='') as handle:
        cols = ['n_positive_quarters','q1_only','operating_months','firm_count',
                'annual_equals_quarterly_mean','annual_equals_rounded_mean',
                'annual_equals_sum_of_rounded_category_means','annual_equals_lone_positive']
        writer = csv.DictWriter(handle,fieldnames=cols)
        writer.writeheader()
        cells = {}
        for r in quarter:
            group = r['positive_quarters'], r['q1_only'], r['operating_months']
            c = cells.setdefault(group,Counter())
            c['firm_count'] += 1
            c['annual_equals_quarterly_mean'] += r['salaried']==r['quarterly_mean_salaried']
            c['annual_equals_rounded_mean'] += r['salaried']==r['rounded_quarterly_mean']
            c['annual_equals_sum_of_rounded_category_means'] += r['salaried']==r['sum_rounded_category_means']
            c['annual_equals_lone_positive'] += r['annual_equals_lone_positive']==1
        for group,c in sorted(cells.items(), key=lambda entry:repr(entry[0])):
            writer.writerow(dict(zip(cols[:3],group)) | c)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    parser.add_argument('outdir',type=Path)
    args = parser.parse_args()
    main(args.archive, args.outdir)
