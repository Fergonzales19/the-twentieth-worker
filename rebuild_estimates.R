# Run from any location: Rscript /path/to/rebuild_estimates.R
args <- commandArgs(FALSE)
src <- grep("^--file=",args,value=TRUE)
script <- if (length(src)) sub("^--file=","",src[1]) else args[match("-f",args)+1]
setwd(dirname(normalizePath(script)))
doc <- readLines("Peru_20_workers.Rmd",warn=FALSE,encoding="UTF-8")
# Each listed chunk is shared with the R Markdown notebook. Presentation-only
# chunks (HTML tables and charts) are not needed for estimation.
needed <- c("read-data","estimators","median-inference","mass-balance","concentration-diagnostics",
            "location-and-deletion","fee-curve","dilution","reporting-diagnostics","export-results")
tab <- function(x,...) invisible(x)
for (id in needed) {
  start <- grep(paste0("^```\\{r ",id,"[,}]"),doc)
  stopifnot(length(start)==1L)
  end <- which(seq_along(doc)>start & doc=="```")[1]
  eval(parse(text=doc[(start+1):(end-1)]),envir=.GlobalEnv)
}
stopifnot(sum(audit$usable)==71942L,all(headcounts$below_n>0),
  abs(subset(dens,year==2019 & spec=="main" & window=="17-20")$pct-53.17384)<0.0001)
