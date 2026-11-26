# The Twentieth Worker
## Payroll Bunching and Workforce Composition in Peru

Fernando Jhair Gonzales Tinoco · Working paper, version 1.1 · November 2026

[Read the paper](The_Twentieth_Worker.pdf) · [Policy brief](policy/Hiring_the_Twentieth_Worker.pdf) · [ENE replication notebook](Peru_20_workers.Rmd)

In Peru, several labor obligations change around twenty employees. In the 2019 National Enterprise Survey, there were 2.80 times as many employers with 17–20 salaried workers as with 21–24. Three estimates of the underlying distribution agree that the drop through twenty is unusually steep. They differ sharply on how much of the excess below has a counterpart above. For every hundred excess firms with 17–20 workers, the estimates imply one, 31, or 103 missing firms with 21–24.

The analysis draws on five rounds of the *Encuesta Nacional de Empresas* (ENE), covering employment in 2014, 2015, 2016, 2017 and 2019. A separate survey, the *Encuesta Económica Anual* (EEA), follows firms across four quarters of 2019.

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
