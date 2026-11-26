# The Twentieth Worker
## Payroll Bunching and Workforce Composition in Peru

Fernando Jhair Gonzales Tinoco · Working paper, version 1.1 · November 2026

[Read the paper](The_Twentieth_Worker.pdf) · [Policy brief](policy/Hiring_the_Twentieth_Worker.pdf) · [ENE replication notebook](Peru_20_workers.Rmd)

### Abstract

In Peru, employers must form a safety committee at twenty workers and share profits above twenty. In 2026, the OECD recommended redesigning profit sharing to avoid the jump at that size. I study how firms are distributed around this threshold using five rounds of the National Enterprise Survey (2014-2019). In every round there are more firms with 17-20 salaried workers than neighboring sizes predict. In 2019 there were 2.8 firms at 17-20 for each firm at 21-24, against 1.4 to 1.7 under three alternative trends. In 2016, tax records show a smaller estimated excess at 17-19 workers than the survey does at those same sizes. Fee-based work shows no consistent rise as firms approach twenty. In 2019 the share of firms using it differs by 0.8 percentage points from firms with 13-16 workers (95 percent interval -9.7 to 11.4). In quarterly data, firms at nineteen workers grow about as often as firms at 16-18, a difference of 0.9 points (-4.9 to 6.6). The size distribution does not reveal how many jobs were forgone.

### Reproduce the ENE estimates

From the repository root, run:

```sh
Rscript rebuild_estimates.R
```

Base R reads the five compressed extracts in `data/` and writes the estimates to `results/`. Appendix B.2 of [Patel and Murillo (2026)](https://www.eshaanpatel.com/JMP.pdf) supplies the published SUNAT estimate in Table 3. The R code applies their estimator to the 2016 ENE. The underlying tax records are confidential.

| Paper result | Replication output |
| --- | --- |
| Table 1. Sample coverage and payroll counts | [Coverage](results/wave_coverage.csv), [headcounts](results/headcounts.csv), [sample checks](results/audit.csv) |
| Figure 1 and Table 2. The 2019 payroll distribution | [Counts by size](results/fitted_cells.csv), [two quasi-Poisson fits](results/mass_balance_2019.csv), [quartic fit](results/mass_benchmark_2019.csv), [quartic predictions by size](results/quartic_cells_2019.csv) |
| Table 3. ENE and SUNAT in 2016 | [Administrative benchmark](results/administrative_benchmark_2016.csv) |
| Figure 2. Bunching and fee-based work by year | [Payroll estimates](results/dens.csv), [fee-based work](results/shares.csv) |
| Table 4. Payroll growth in the following quarter | [Weighted and unweighted EEA estimates](EEA/resultados/crecimiento_19_superiores.csv) |
| Appendices A–E | [ENE results](results/) and [estimation notebook](Peru_20_workers.Rmd) |

[PRODUCE and INEI](https://www.producempresarial.pe/encuestas-empresas/) provide the original ENE data and survey documentation. The extracts contain the variables used in the analysis. [Source filenames and SHA-256 checksums](source-checksums.csv) identify the five releases and their corresponding extracts.

### Reproduce the EEA estimates

Download the [2020 EEA archive](https://www.inei.gob.pe/media/DATOS_ABIERTOS/EEA/DATA/2020.zip) into `EEA/`. From the repository root, run:

```sh
cd EEA
python3 extract.py 2020.zip datos
python3 annual.py 2020.zip datos
Rscript densidad.R datos/firm_quarters.csv datos/annual_firms.csv resultados
Rscript crecimiento.R datos/firm_quarters.csv resultados
Rscript figura.R resultados
cp datos/extraction_audit.csv datos/annual_measure_audit.csv resultados/
cd ..
```

These commands use Python’s standard library and base R. The [EEA documentation](EEA/LEEME.md) explains how the quarterly payroll measures were constructed and how to repeat the historical comparison using the [2010 EEA archive](https://www.inei.gob.pe/media/DATOS_ABIERTOS/EEA/DATA/2010.zip). Only aggregate EEA outputs are distributed here.

### Build the paper

The manuscript draws its tables and figures from the distributed results. With Python 3 and Poppler’s `pdftoppm` installed, run the following from the repository root:

```sh
python3 -m pip install -r requirements.txt
python3 manuscript.py --results results --out build
soffice --headless --convert-to pdf --outdir build build/The_Twentieth_Worker.docx
```

The last command requires LibreOffice. Word can also export the generated document as a PDF. The paper uses Times New Roman. The reference build used R 4.6.2, Python 3.12.14, python-docx 1.2.0, ReportLab 4.4.9, Pillow 13.0.0 and Poppler 26.11.0.
