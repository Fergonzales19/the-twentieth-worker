"""Count EEA 2010 trade F2 respondents by salaried employment in 2009.

Usage: python3 trade2009.py 2010.zip output_directory
ZIP: https://www.inei.gob.pe/media/DATOS_ABIERTOS/EEA/DATA/2010.zip
Questionnaire: https://proyectos.inei.gob.pe/iinei/srienaho/Descarga/DocumentosMetodologicos/2010-105/EEA_F2_Comercio.pdf

The F2 cover specifies CIIU Rev. 4 and treats class 4520 as services. Report
the recorded directory codes even when the company's F2 form disagrees.
"""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile


ANNUAL_SALARIED_KEYS = (1, 6, 12, 18, 24)


def records(archive, filename):
    name, = [n for n in archive.namelist() if Path(n).name.lower() == filename]
    with archive.open(name) as raw, io.TextIOWrapper(raw, encoding="latin1") as text:
        for row in csv.DictReader(text, delimiter=";"):
            yield {k.strip().upper(): v.strip() for k, v in row.items()}


def directory(archive):
    codes = {}
    for row in records(archive, "a2009_cap_01.csv"):
        if (row["CODSECTOR"], row["CODFORMATO"], int(row["NROESTABLEC"])) != ("04", "F2", 0):
            continue
        firm = row["IRUC"]
        if firm in codes or not re.fullmatch(r"[0-9]{4}", row["CIIU"]):
            raise ValueError("Invalid firm record in directory")
        codes[firm] = row["CIIU"]
    return codes


def salaried_counts(archive, codes):
    firms = defaultdict(dict)
    for row in records(archive, "a2009_s04_ff2_c14_1.csv"):
        firm, key = row["IRUC"], int(row["CLAVE"])
        if (int(row["NROESTABLEC"]), row["FLAGESTABLECIMIENTO"]) != (0, "1"):
            raise ValueError("Unexpected establishment record")
        cells = firms[firm]
        if key in cells:
            raise ValueError("Repeated personnel cell")
        cells[key] = row["P01"]
    if set(firms) != set(codes):
        raise ValueError("Personnel and enterprise directory IDs disagree")
    for firm, cells in firms.items():
        # Sparse table omits entire inapplicable categories. Distinguish those
        # from a published row with an empty count. No such blanks in this file.
        fields = [cells.get(key, "0") for key in ANNUAL_SALARIED_KEYS]
        if not all(re.fullmatch(r"[0-9]+", value) for value in fields):
            raise ValueError("Invalid or missing published personnel count")
        yield codes[firm], sum(map(int, fields))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    with ZipFile(args.archive) as archive:
        codes = directory(archive)
        records_by_firm = list(salaried_counts(archive, codes))
        csv_files = [n for n in archive.namelist() if n.lower().endswith(".csv")]
        for name in csv_files:
            with archive.open(name) as stream:
                header = stream.readline().decode("latin1").strip()
            if re.search(r"factor|fac_exp|expans|ponder|peso|fexp", header, re.I):
                raise ValueError(f"Review possible survey weight in {name}")

    counts = defaultdict(Counter)
    for code, size in records_by_firm:
        division = code[:2]
        counts["F2_all"][size] += 1
        if division != "45":
            counts["F2_drop_45"][size] += 1
        if division in {"46", "47"}:
            counts["F2_only_46_47"][size] += 1
        if division in {"45", "46", "47"}:
            counts["F2_only_45_46_47"][size] += 1
        else:
            counts["F2_outside_45_46_47"][size] += 1
        if division == "45":
            counts["F2_only_45"][size] += 1
    args.output_directory.mkdir(parents=True, exist_ok=True)
    dest = args.output_directory / "comercio_2009_ciiu.csv"
    with dest.open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["domain", "firms_all_sizes", "salaried", "respondent_count",
                         "weighted_count", "weight_available", "classification"])
        for domain, tally in sorted(counts.items()):
            for size in range(17, 26):
                writer.writerow([domain, sum(tally.values()), size, tally[size], "", 0, "CIIU_Rev4"])
            print(domain, sum(tally.values()), "at 19/20", tally[19], tally[20])
    ct = Counter(codes.values())
    print("Directory F2 firms:", len(codes), "with class 4520:", ct["4520"])
    print("CSV headers audited for expansion factors:", len(csv_files))


if __name__ == "__main__":
    main()
