# Rscript densidad.R quarter_file annual_file output_dir
args <- commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==3L)
dest <- args[3]; dir.create(dest,recursive=TRUE,showWarnings=FALSE)
read_input <- function(file) read.csv(file,colClasses="character",na.strings=c("","NA"))
p <- read_input(args[1]); p$salaried <- as.numeric(p$salaried); p$q <- as.integer(p$q)
p$weight <- as.numeric(p$weight)
stopifnot(!anyDuplicated(p[c("firm","q")]), all(table(p$firm)==4L), all(p$weight>0),
          !anyNA(p[c("salaried","weight","division")]))
annual <- read_input(args[2]); annual$salaried <- as.numeric(annual$salaried); annual$weight <- as.numeric(annual$weight)
annual <- subset(annual, !is.na(salaried) & weight>0)
annual_quarter_panel <- annual[match(unique(p$firm),annual$firm),]
stopifnot(!anyNA(annual_quarter_panel$firm), !anyDuplicated(annual$firm))
keep <- c("firm","division","salaried","weight")
samples <- list(origins=p[p$q<4,keep], quarters=p[,keep], annual_same=annual_quarter_panel[,keep])
positive <- ave(p$salaried,p$firm,FUN=min)>0
samples$origins_positive_four <- p[p$q<4 & positive,keep]
for(q in 1:4) samples[[paste0("Q",q)]] <- p[p$q==q,keep]
if(nrow(annual)>nrow(annual_quarter_panel)) samples[["annual_all_available"]] <- annual[,keep]

# Within-division, with-replacement variance after summing all contributions for
# the same enterprise. One cluster per survey respondent. Linearization includes
# changes in the fitted curve when a weighted size cell changes.
cluster_se <- function(u,division) {
  squared <- lapply(split(u,division),function(x) {
    n <- length(x)
    if(n==1) return(x^2)
    sum((x-mean(x))^2)*n/(n-1)
  })
  sqrt(sum(unlist(squared)))
}
fit_dist <- function(d,spec) {
  sizes <- if(spec=="quartic") 8:32 else 8:35
  ref <- !(sizes %in% 17:24)
  k <- match(d$salaried,sizes)
  obs <- vapply(sizes,function(s) sum(d$weight[d$salaried==s]),numeric(1))
  if(spec=="quartic") {
    h <- (sizes-20)/10
    X <- cbind(1,h,h^2,h^3,h^4,sizes%%5==0 & sizes%%10!=0,sizes%%10==0)
    A <- X[ref,,drop=FALSE]
    map <- X %*% qr.solve(A,diag(sum(ref)))
    stopifnot(all(obs[ref]>0))
    pred <- drop(exp(map %*% log(obs[ref])))
    Jref <- sweep(map*pred,2,obs[ref],"/")
  } else {
    X <- cbind(1,if(spec=="level") sizes else log(sizes),sizes%%5==0,sizes%%10==0)
    A <- X[ref,,drop=FALSE]
    fit <- glm.fit(A,obs[ref],family=quasipoisson("log"))
    stopifnot(fit$converged)
    pred <- drop(exp(X %*% fit$coefficients))
    Jref <- (X %*% solve(crossprod(A,pred[ref]*A),t(A)))*pred
  }
  J <- matrix(0,length(sizes),length(sizes)); J[,ref] <- Jref
  obs_expected <- function(band) {
    inside <- sizes %in% band
    so <- sum(obs[inside]); sp <- sum(pred[inside])
    list(o=so,e=sp,b=log(so/sp),g=as.numeric(inside)/so-colSums(J[inside,,drop=FALSE])/sp)
  }
  bands <- list(at19=19,at20=20,lower=17:20,upper=21:24)
  v <- lapply(bands,obs_expected)
  v$relative <- list(o=v$lower$o/v$upper$o,e=v$lower$e/v$upper$e,
                     b=v$lower$b-v$upper$b,g=v$lower$g-v$upper$g)
  rr <- list(); grad <- list()
  for (band in names(v)) {
    s <- v[[band]]; u <- numeric(nrow(d))
    valid <- !is.na(k); u[valid] <- s$g[k[valid]]*d$weight[valid]
    uf <- rowsum(u,d$firm); ids <- rownames(uf)
    div <- d$division[match(ids,d$firm)]
    se <- cluster_se(as.numeric(uf),div)
    rr[[band]] <- data.frame(band=band,observed=s$o,expected=s$e,
            excess_pct=100*expm1(s$b),low95=100*expm1(s$b-qnorm(.975)*se),
            high95=100*expm1(s$b+qnorm(.975)*se))
    # Influence on percentage-point scale for paired same-firm comparisons.
    grad[[band]] <- setNames(100*exp(s$b)*as.numeric(uf),ids)
  }
  list(summary=do.call(rbind,rr), grad=grad, cells=data.frame(size=sizes,obs=obs,fitted=pred))
}
results <- cells <- fits <- list()
for (sam in names(samples)) {
  d <- samples[[sam]]
  # Mean weighted number of firms per quarter, not a total across repeated firms.
  if(sam %in% c("origins","origins_positive_four")) d$weight <- d$weight/3
  if(sam=="quarters") d$weight <- d$weight/4
  for(spec in c("baseline","level","quartic")) {
    key <- paste(sam,spec,sep=".")
    f <- fit_dist(d,spec)
    results[[key]] <- cbind(sample=sam,spec=spec,f$summary)
    cells[[key]] <- cbind(sample=sam,spec=spec,f$cells)
    if(spec=="baseline") fits[[sam]] <- f
  }
}
write.csv(do.call(rbind,results),file.path(dest,"densidad.csv"),row.names=FALSE)
write.csv(do.call(rbind,cells),file.path(dest,"celdas.csv"),row.names=FALSE)
paired <- lapply(c("lower","at19"),function(band) {
  a <- fits$annual_same; q <- fits$quarters
  id <- names(a$grad[[band]])
  gdiff <- a$grad[[band]] - q$grad[[band]][id]
  se <- cluster_se(gdiff,annual_quarter_panel$division[match(id,annual_quarter_panel$firm)])
  delta <- a$summary[band,"excess_pct"] - q$summary[band,"excess_pct"]
  data.frame(band=band,delta_pp=delta,low95=delta-qnorm(.975)*se,high95=delta+qnorm(.975)*se)
})
write.csv(do.call(rbind,paired),file.path(dest,"anual_menos_trimestral.csv"),row.names=FALSE)
