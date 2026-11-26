"""Generate the manuscript figures using the CSVs exported by rebuild_estimates.R.

Usage: python figures.py --results results --out artwork
Requires ReportLab and pdftoppm (Poppler).
"""
import argparse
import csv
from pathlib import Path
import shutil
import subprocess

from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Circle, Drawing, Line, PolyLine, Rect, String
from reportlab.lib.colors import HexColor

WIDTH = 446.4  # 6.2 inches, in points
BLACK = "#181818"
GRAY = "#595959"
GRID = "#d6d6d6"
BAR = "#adadad"
WHITE = "#ffffff"
BASE = Path(__file__).resolve().parent


def read_csv(results, stem):
    with (results / (stem + ".csv")).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


class Plot:
    """Primitives in points, measured down from the top of the figure."""
    def __init__(self, height):
        self.height = height
        self.drawing = Drawing(WIDTH, height)
        self.box(0, 0, WIDTH, height, WHITE)

    def box(self, x, y, w, h, fill):
        self.drawing.add(Rect(x, self.height-y-h, w, h, fillColor=HexColor(fill), strokeColor=None))

    def path(self, points, color=BLACK, width=.7, dash=None):
        coords = [v for x, y in points for v in (x, self.height-y)]
        self.drawing.add(PolyLine(coords, strokeColor=HexColor(color), strokeWidth=width,
                                  strokeDashArray=dash, fillColor=None, strokeLineJoin=1))

    def line(self, x, y, x2, y2, color=BLACK, width=.7, dash=None):
        self.drawing.add(Line(x, self.height-y, x2, self.height-y2, strokeColor=HexColor(color),
                              strokeWidth=width, strokeDashArray=dash))

    def text(self, x, y, s, size=9, anchor="start", bold=False, color=BLACK):
        font = "Times-Bold" if bold else "Times-Roman"
        self.drawing.add(String(x, self.height-y, str(s), fontName=font, fontSize=size,
                                textAnchor=anchor, fillColor=HexColor(color)))

    def dot(self, x, y, r=2.1):
        self.drawing.add(Circle(x, self.height-y, r, fillColor=HexColor(BLACK), strokeColor=None))


def exact_sizes(results):
    rows = read_csv(results, "fitted_cells")
    cells = {}
    for spec in ("main", "linear"):
        cells[spec] = {int(row["k"]): row for row in rows if row["spec"] == "2019_" + spec}
    cells["quartic"] = {int(r["k"]): r for r in read_csv(results, "quartic_cells_2019")}
    sizes = list(range(13, 28))
    for k in sizes:
        assert cells["main"][k]["counts"] == cells["linear"][k]["counts"]
    figure = Plot(201)
    first, last, top, bottom = 38, 441, 31, 147
    step = (last - first) / len(sizes)
    x = lambda k: first + (k-sizes[0]+.5)*step
    y = lambda count: bottom - count*(bottom-top)/4000
    figure.text(first, 9, "Weighted number of firms", 9.5)
    for v in (0, 1000, 2000, 3000, 4000):
        figure.line(first, y(v), last, y(v), GRID if v else GRAY, .4 if v else .65)
        figure.text(first-5, y(v)+3, f"{v:,}", 9, anchor="end")
    for k in sizes:
        n = float(cells["main"][k]["counts"])
        figure.box(x(k)-step*.31, y(n), step*.62, bottom-y(n), BAR)
        figure.text(x(k), bottom+12, str(k), size=9, anchor="middle")
    for spec, dash in (("main", None), ("linear", [3.8, 2.2]), ("quartic", [1.0, 2.0])):
        curve = [(x(k), y(float(cells[spec][k]["pred"]))) for k in sizes]
        figure.path(curve, BLACK, 1.2, dash)
    for low, high in ((17,20), (21,24)):
        left, right = x(low)-step*.43, x(high)+step*.43
        figure.path([(left,25),(left,22),(right,22),(right,25)],GRAY,.7)
        figure.text((left+right)/2, 18.3, f"{low}–{high}", 9, anchor="middle")
    figure.text((first+last)/2, 174, "Salaried workers per firm", 10, anchor="middle")
    figure.box(20,186.3,13,6.7,BAR)
    figure.text(37,193,"Survey estimate",9.3)
    for start, title, dash in [(114, "Log headcount", None), (218, "Headcount in levels", [3.8,2.2]),
                               (336, "Published quartic", [1,2])]:
        figure.line(start,190,start+15,190,BLACK,1.2,dash)
        figure.text(start+19,193,title,9.3)
    return figure


def across_waves(results):
    density = {int(r["year"]):r for r in read_csv(results, "dens")
               if r["spec"]=="main" and r["window"]=="17-20"}
    fee = {int(r["year"]):r for r in read_csv(results, "shares")
           if r["outcome"]=="fee" and r["domain"]=="all" and r["pair"]=="approach" and r["quantity"]=="any"}
    years = sorted(density)
    assert years == sorted(fee) == [2014,2015,2016,2017,2019]
    figure = Plot(149)
    figure.text(1,45,"Year",8.8,bold=True)
    offsets = {yr:54+i*15.3 for i,yr in enumerate(years)}
    for year, y in offsets.items():
        figure.text(1,y+3,str(year),9.1)
    panels = [(35,204,229,(-20,400),[0,100,200,300,400],"A.  Firms with 17–20 salaried workers",
               "Excess over the fitted count (%)",density,"pct"),
              (256,417,445,(-50,20),[-40,-20,0,20],"B.  Firms using fee-based workers",
               "17–20 minus 13–16 (percentage points)",fee,"gap")]
    for left,right,estimate_x,limits,ticks,title,subtitle,series,key in panels:
        loc = lambda v: left+(right-left)*(v-limits[0])/(limits[1]-limits[0])
        figure.text(left,12,title,10.1,bold=True)
        figure.text(left,25.2,subtitle,9.2)
        figure.text(estimate_x,45,"Est.",8.4,anchor="end")
        for v in ticks:
            xpos=loc(v)
            figure.line(xpos,48,xpos,122,GRAY if v==0 else GRID,.8 if v==0 else .4)
            figure.text(xpos,136,str(v).replace("-","−"),8.7,anchor="middle")
        figure.line(left,122,right,122,GRAY,.55)
        for year,y in offsets.items():
            row=series[year]
            v,lo,hi = (float(row[k]) for k in (key,"low","high"))
            assert limits[0] <= lo <= v <= hi <= limits[1]
            figure.line(loc(lo),y,loc(hi),y,BLACK,1)
            for bound in (lo,hi):
                figure.line(loc(bound),y-2,loc(bound),y+2,BLACK,.75)
            figure.dot(loc(v),y,2.2)
            figure.text(estimate_x,y+2.9,f"{v:.1f}".replace("-","−"),9,anchor="end")
    return figure


def build_figures(results, output):
    output.mkdir(parents=True, exist_ok=True)
    raster = shutil.which("pdftoppm")
    if raster is None:
        raise RuntimeError("Install Poppler and put pdftoppm on PATH to rebuild the manuscript figures.")
    for name,figure in (("figure_1",exact_sizes(results)), ("figure_2",across_waves(results))):
        pdf = output / (name+".pdf")
        renderPDF.drawToFile(figure.drawing, str(pdf))
        renderSVG.drawToFile(figure.drawing, str(output / (name+".svg")))
        subprocess.run(
            [raster, "-r", "360", "-png", "-singlefile", str(pdf), str(output / name)],
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results",type=Path,default=BASE/"results")
    parser.add_argument("--out", "--output", dest="output", type=Path, default=BASE/"artwork")
    args=parser.parse_args()
    build_figures(args.results,args.output)
