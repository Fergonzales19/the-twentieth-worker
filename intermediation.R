# Supplementary outcomes for personnel supplied by labor intermediaries.
# Run in the replication directory, alongside Peru_20_workers.Rmd and data/.
# All estimates use the original inclusion checks, weights and variance estimator.
local({
  notebook <- readLines("Peru_20_workers.Rmd", encoding = "UTF-8", warn = FALSE)
  chunk <- function(name) {
    start <- grep(paste0("^```\\{r ", name, "[,}]"), notebook)
    stopifnot(length(start) == 1L)
    end <- which(seq_along(notebook) > start & notebook == "```")[1]
    notebook[(start + 1L):(end - 1L)]
  }
  read_data <- chunk("read-data")
  original_field <- "broad=broad,fee=fee,"
  dat_line <- grep(original_field, read_data, fixed = TRUE)
  stopifnot(length(dat_line) == 1L)
  # The 2015 edition uses item 13, the 2016–18 editions item 11,
  # and the 2019 edition item 14. This count is separate from both broad and fee.
  read_data[dat_line] <- sub(
    original_field,
    "broad=broad,fee=fee,agency=x[[if (mid) 11 else if (ed==2015) 13 else 14]],",
    read_data[dat_line], fixed = TRUE
  )
  eval(parse(text = read_data), envir = environment())
  # Reuse the notebook's own estimators, including the existing fee contrasts
  # that provide a check on sample membership in each pair of size windows.
  eval(parse(text = chunk("estimators")), envir = environment())
  answers <- list()
  for (yr in years) {
    d <- waves[[as.character(yr)]]$d
    stopifnot(all(is.finite(d$agency)), all(d$agency >= 0 & d$agency == floor(d$agency)))
    fee_reference <- subset(shares, year == yr & pair == "approach" & outcome == "fee" &
                            domain == "all" & quantity == "any")
    outcomes <- list(intermediary = d$agency, fee_or_intermediary = d$fee + d$agency)
    for (name in names(outcomes)) {
      for (quantity in c("any", "count")) {
        y <- outcomes[[name]]
        b <- pairs$approach
        g <- groups(d, b, rep(TRUE, nrow(d)))
        estimate <- contrast(d, b, y, rep(TRUE, nrow(d)), mean_count = quantity == "count")
        stopifnot(nrow(fee_reference) == 1L, estimate$nL == fee_reference$nL,
                  estimate$nR == fee_reference$nR)
        # Keep observed positive reporters alongside the weighted statistics.
        observed <- vapply(g, function(i) sum(y[i] > 0), integer(1))
        answers[[length(answers) + 1L]] <- cbind(
          data.frame(year = yr, edition = editions[match(yr, years)], pair = "approach",
                     outcome = name, domain = "all", quantity = quantity,
                     positive_left = observed[1], positive_right = observed[2]), estimate
        )
      }
    }
  }
  table <- do.call(rbind, answers)
  # A family comprises the five reference years for one outcome and quantity.
  family <- interaction(table$outcome, table$quantity, drop = TRUE)
  table$p_holm <- ave(table$p, family, FUN = function(p) p.adjust(p, method = "holm"))
  table$p_holm_appendix <- p.adjust(table$p, method = "holm")
  dir.create("results", showWarnings = FALSE)
  write.csv(table, "results/intermediation.csv", row.names = FALSE)
})
