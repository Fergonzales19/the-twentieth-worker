# Patel and Murillo (2026), appendix B.2. The same fit is used in both waves.
quartic_fit <- function(d) {
  sizes <- 8:32
  counts <- vapply(sizes, function(k) sum(d$w[d$s == k]), numeric(1))
  reference <- !(sizes %in% 17:24)
  stopifnot(all(counts[reference] > 0))
  h <- (sizes - 20) / 10
  X <- cbind(1, h, h^2, h^3, h^4, sizes %% 5 == 0 & sizes %% 10 != 0, sizes %% 10 == 0)
  # Excluding 17:24 is equivalent to adding a dummy for each excluded size.
  projection <- qr.solve(X[reference, , drop = FALSE], diag(sum(reference)))
  fitted <- exp(drop(X %*% projection %*% log(counts[reference])))
  # Jacobian of the fitted cell counts with respect to all observed cell counts.
  jac <- matrix(0, length(sizes), length(sizes))
  jac[, reference] <- sweep((X %*% projection) * fitted, 2, counts[reference], "/")
  cell <- match(d$s, sizes)
  se <- function(gradient) {
    inside <- !is.na(cell)
    influence <- numeric(nrow(d))
    influence[inside] <- gradient[cell[inside]] * d$w[inside]
    sqrt(vc(influence, d$div)[1, 1])
  }
  window <- function(k) {
    mask <- sizes %in% k
    observed <- sum(counts[mask])
    expected <- sum(fitted[mask])
    fitted_gradient <- colSums(jac[mask, , drop=FALSE])
    log_gradient <- as.numeric(mask) / observed - fitted_gradient / expected
    list(observed=observed, expected=expected, log_gradient=log_gradient,
         excess_gradient=as.numeric(mask) - fitted_gradient)
  }
  list(window=window, se=se, cells=data.frame(k=sizes, counts=counts, pred=fitted))
}

benchmark_2016 <- function(d) {
  fit <- quartic_fit(d)
  lower <- fit$window(17:19)
  ratio <- lower$observed / lower$expected
  se_log <- fit$se(lower$log_gradient)
  ci <- 100 * expm1(log(ratio) + c(-1, 1) * qnorm(.975) * se_log)
  sunat_b <- 0.64
  data.frame(year=2016L, n_lower=3L, respondents=sum(d$s %in% 17:19),
    observed=lower$observed, expected=lower$expected, b=3*(ratio-1),
    pct=100*(ratio-1), low=ci[1], high=ci[2], se_log=se_log,
    sunat_b=sunat_b, sunat_se_b=0.25, sunat_pct=100*sunat_b/3)
}

mass_benchmark_2019 <- function(fit) {
  lower <- fit$window(17:20)
  upper <- fit$window(21:24)
  observed_ratio <- lower$observed / upper$observed
  fitted_ratio <- lower$expected / upper$expected
  relative <- observed_ratio / fitted_ratio
  se <- fit$se(lower$log_gradient - upper$log_gradient)
  ci <- relative * exp(c(-1, 1) * qnorm(.975) * se)
  excess <- lower$observed - lower$expected
  shortfall <- upper$expected - upper$observed
  # Additive contrasts avoid dividing by an estimated excess for inference.
  excess_se <- fit$se(lower$excess_gradient)
  shortfall_se <- fit$se(upper$excess_gradient)
  net <- excess - shortfall
  net_se <- fit$se(lower$excess_gradient + upper$excess_gradient)
  z <- qnorm(.975)
  data.frame(spec="published_quartic", observed_low=lower$observed, observed_high=upper$observed,
    fitted_low=lower$expected, fitted_high=upper$expected, observed_ratio=observed_ratio,
    fitted_ratio=fitted_ratio, relative=relative, ci_low=ci[1], ci_high=ci[2],
    excess=excess, shortfall=shortfall, fraction=100*shortfall/excess,
    excess_low=excess-z*excess_se, excess_high=excess+z*excess_se,
    shortfall_low=shortfall-z*shortfall_se, shortfall_high=shortfall+z*shortfall_se,
    net=net, net_low=net-z*net_se, net_high=net+z*net_se)
}

administrative_benchmark <- benchmark_2016(waves[["2016"]]$d)
write.csv(administrative_benchmark, file.path("results", "administrative_benchmark_2016.csv"),
          row.names=FALSE)
quartic_2019 <- quartic_fit(waves[["2019"]]$d)
mass_quartic <- mass_benchmark_2019(quartic_2019)
stopifnot(isTRUE(all.equal(mass_quartic$observed_low, mass_balance$observed_low[1])),
          isTRUE(all.equal(mass_quartic$observed_high, mass_balance$observed_high[1])))
write.csv(mass_quartic, file.path("results", "mass_benchmark_2019.csv"), row.names=FALSE)
write.csv(quartic_2019$cells, file.path("results", "quartic_cells_2019.csv"), row.names=FALSE)
