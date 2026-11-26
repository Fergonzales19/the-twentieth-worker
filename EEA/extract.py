"""Extract quarterly employment, enterprise level, from Peru's EEA 2020 (2019).

Usage: python3 extract.py 2020.zip output_directory
Source: https://www.inei.gob.pe/media/DATOS_ABIERTOS/EEA/DATA/2020.zip
Tables and keys refer to the embedded Diccionario_Variables PDFs.
"""
import argparse
import csv
import io
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile


# The fourteen sector-format questionnaires containing comparable enterprise
# quarter cells. The ten M questionnaires only report annual-average headcounts.
QUARTER_FORMS = {
    ("001", "F2"), ("003", "F2"), ("004", "F1"), ("005", "F2"),
    ("007", "F2"), ("008", "F2"), ("010", "A"), ("010", "F2"),
    ("011", "D2"), ("012", "F2"), ("013", "F2"), ("014", "F2"),
    ("015", "F2"), ("016", "F2"),
}
FIRST_QUARTER_PAYROLL_KEYS = (1, 6, 11, 16, 21)
FIRST_QUARTER_CONTRACT_KEYS = {"locators": 33, "agency": 43, "commission": 38}
PERSONNEL_TABLE = re.compile(r"a2019_s(\d+)_f([a-z0-9]+)_c0?11_1\.csv$", re.I)


def records(archive, path):
    with archive.open(path) as binary, io.TextIOWrapper(binary, encoding="latin1") as text:
        for row in csv.DictReader(text, delimiter=";"):
            yield {k.strip().upper(): v.strip() for k, v in row.items()}


def number(text):
    try:
        value = float(text.replace(",", "."))
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def count(text):
    value = number(text)
    return int(value) if value is not None and value >= 0 and value.is_integer() else None


def directory(archive):
    match, = [n for n in archive.namelist() if Path(n).name.lower() == "a2019_cap_01.csv"]
    firms = {}
    for r in records(archive, match):
        if int(r["NROESTABLEC"]) != 0:
            continue
        firm = r["IRUC"]
        if firm in firms:
            raise ValueError(f"Duplicate firm in general information: {firm}")
        firms[firm] = r
    return firms


def read_table(archive, path, sector, form):
    panels = defaultdict(dict)
    weights = {}
    for r in records(archive, path):
        if (int(r["FLAGESTABLECIMIENTO"]), int(r["NROESTABLEC"])) != (1, 0):
            raise ValueError(f"Unexpected non-enterprise record in {path}")
        if (r["CODSECTOR"], r["CODFORMATO"]) != (sector, form):
            raise ValueError(f"Sector or form mismatch in {path}")
        firm, key = r["IRUC"], int(r["CLAVE"])
        cells = panels[firm]
        if key in cells:
            raise ValueError(f"Duplicate cell: {firm} key {key}")
        cells[key] = count(r["DATO1"])  # Missing and explicit zero have different meanings.
        weight = number(r["FAC_EXP"])
        if firm in weights and weights[firm] != weight:
            raise ValueError(f"Expansion weight varies across cells for {firm}")
        weights[firm] = weight
    return panels, weights


def analyze(archive, quarters):
    general = directory(archive)
    seen_firms, seen_forms = set(), set()
    audit = []
    for path in archive.namelist():
        match = PERSONNEL_TABLE.fullmatch(Path(path).name)
        if not match:
            continue
        sector, form = match[1].zfill(3), match[2].upper()
        if (sector, form) in seen_forms or (sector, form) not in QUARTER_FORMS:
            raise ValueError(f"Unexpected table: {path}")
        seen_forms.add((sector, form))
        panels, weights = read_table(archive, path, sector, form)
        totals = Counter()
        for firm, cells in sorted(panels.items()):
            if firm in seen_firms:
                raise ValueError(f"Firm appears in multiple forms: {firm}")
            seen_firms.add(firm)
            company = general[firm]
            if (sector, form) != (company["CODSECTOR"], company["CODFORMATO"]):
                raise ValueError(f"Directory sector or form mismatch for {firm}")
            weight = weights[firm]
            if weight != number(company["FAC_EXP"]):
                raise ValueError(f"Directory expansion weight mismatch for {firm}")
            valid_weight = weight is not None and weight > 0
            totals["firms"] += 1
            totals["positive_weight_firms"] += valid_weight
            complete = True
            for offset in range(4):
                groups = [cells.get(key + offset) for key in FIRST_QUARTER_PAYROLL_KEYS]
                contracts = {k: cells.get(key + offset) for k, key in FIRST_QUARTER_CONTRACT_KEYS.items()}
                salaried = sum(groups) if all(v is not None for v in groups) else None
                if salaried is None or contracts["locators"] is None or contracts["agency"] is None:
                    complete = False
                totals["complete_payroll_quarters"] += salaried is not None
                totals["complete_locators_quarters"] += contracts["locators"] is not None
                totals["complete_agency_quarters"] += contracts["agency"] is not None
                ciiu = company["CIIU"]
                quarters.writerow(dict(firm=firm, sector=sector, form=form,
                                       division=ciiu[:2] if re.fullmatch(r"\d{4}", ciiu) else "",
                                       ciiu=ciiu, department=company["CCDD"], stratum="",
                                       q=offset + 1, weight=weight if valid_weight else "",
                                       salaried=salaried, **contracts))
            totals["complete_firms"] += complete and valid_weight
        audit.append(dict(sector=sector, form=form, path=Path(path).name, **totals))
    if seen_forms != QUARTER_FORMS:
        raise ValueError(f"Missing expected forms: {QUARTER_FORMS-seen_forms}")
    return audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    dest = args.output_directory
    dest.mkdir(exist_ok=True, parents=True)
    fields = ("firm", "sector", "form", "division", "ciiu", "department", "stratum",
              "q", "weight", "salaried", "locators", "agency", "commission")
    with ZipFile(args.archive) as archive, (dest / "firm_quarters.csv").open("w", newline="") as f:
        quarters = csv.DictWriter(f, fields)
        quarters.writeheader()
        audit = analyze(archive, quarters)
    with (dest / "extraction_audit.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, audit[0].keys())
        writer.writeheader()
        writer.writerows(audit)
    print(f"{len(audit)} sector/form modules; {sum(r['firms'] for r in audit)} unique firms")


if __name__ == "__main__":
    main()
