# Rscript crecimiento.R firm_quarters.csv resultados
# All intervals use a pair of consecutive reported enterprise-quarter means.
args <- commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==2L)
dir.create(args[2], recursive=TRUE, showWarnings=FALSE)
save_result <- function(x, name) write.csv(x, file.path(args[2],name), row.names=FALSE, na="")
panel <- read.csv(args[1], colClasses="character", na.strings=c("","NA"))
for (v in c("q","weight","salaried","locators")) panel[[v]] <- as.numeric(panel[[v]])
stopifnot(!anyDuplicated(panel[c("firm","q")]))
lead <- panel[c("firm","q","salaried","locators")]
names(lead)[3:4] <- c("next_size","next_loc")
lead$q <- lead$q-1L
a <- merge(panel,lead,by=c("firm","q"))
complete <- with(a, is.finite(weight) & weight>0 & !is.na(salaried) & !is.na(next_size) &
                       !is.na(locators) & !is.na(next_loc) & q %in% 1:3)
a <- a[complete,]
a$growth <- as.numeric(a$next_size>a$salaried)
a$more_locators_without_growth <- as.numeric(a$next_size<=a$salaried & a$next_loc>a$locators)
domains <- list(all=a, commerce=a[as.integer(a$sector)==4L,], other=a[as.integer(a$sector)!=4L,])
starts <- list("16-18"=16:18,"18"=18,"20-22"=20:22,"20"=20,"21"=21,"22"=22)

# Weighted regression on two groups without controls gives the difference in
# weighted means. Sum the estimating equation by firm across both groups
# and repeated quarters. CI and MDE approximate; single contrasts, no FPC.
contrast <- function(d, baseline, outcome, weights, adjust) {
  d <- d[d$salaried %in% c(19,baseline),]
  d$at19 <- as.numeric(d$salaried==19)
  d$w <- if (weights) d$weight else 1
  factors <- character()
  if (adjust) {
    if (length(unique(d$sector))>1L) factors <- c(factors,"factor(sector)")
    factors <- c(factors,"factor(q)")
  }
  X <- model.matrix(reformulate(c("at19",factors)), d)
  w <- d$w / mean(d$w)
  fit <- lm.wfit(X, d[[outcome]], w)
  stopifnot(fit$rank==ncol(X))
  k <- match("at19",colnames(X))
  bread <- solve(crossprod(X, X*w))[,k]
  u <- as.numeric(X %*% bread) * w * fit$residuals
  uf <- rowsum(u,d$firm)
  n <- nrow(uf)
  se <- 100*sqrt(n/(n-1)*sum(uf^2))
  delta <- 100*fit$coefficients[[k]]
  ref <- d[d$at19==0,]; at <- d[d$at19==1,]
  data.frame(
    firms_19=length(unique(at$firm)),firms_ref=length(unique(ref$firm)),
    firms_both=length(intersect(unique(ref$firm),unique(at$firm))),
    intervals_19=nrow(at),intervals_ref=nrow(ref),
    events_19=sum(at[[outcome]]),events_ref=sum(ref[[outcome]]),
    observed_pct_19=100*weighted.mean(at[[outcome]],at$w),
    observed_pct_ref=100*weighted.mean(ref[[outcome]],ref$w),
    gap_pp=delta,se_pp=se,lo95=delta-qnorm(.975)*se,hi95=delta+qnorm(.975)*se,
    mde80_pp=(qnorm(.975)+qnorm(.8))*se)
}
settings <- expand.grid(domain=names(domains),baseline=names(starts),weighted=c(TRUE,FALSE),
                        adjustment=c("none","sector_quarter"),outcome=c("growth","more_locators_without_growth"),
                        stringsAsFactors=FALSE)
results <- do.call(rbind,lapply(seq_len(nrow(settings)),function(i) {
  s <- settings[i,]
  cbind(s,contrast(domains[[s$domain]],starts[[s$baseline]],s$outcome,s$weighted,s$adjustment!="none"))
}))
save_result(results,"crecimiento_19_superiores.csv")

# Descriptive accounting, all sizes: mass at the end minus mass at the start
# equals gross inflows from either side minus gross outflows to either side.
flow <- function(d, g) {
  low <- min(g); high <- max(g)
  start <- d$salaried %in% g; end <- d$next_size %in% g
  count <- function(index) sum(d$weight[index])
  influx <- count(!start & end); outflux <- count(start & !end)
  stopifnot(isTRUE(all.equal(count(end)-count(start),influx-outflux,tolerance=1e-8)))
  data.frame(start_mass=count(start),end_mass=count(end),stay=count(start & end),
             in_from_below=count(d$salaried<low & end),in_from_above=count(d$salaried>high & end),
             out_to_below=count(start & d$next_size<low),out_to_above=count(start & d$next_size>high),
             net_change=influx-outflux)
}
groups <- list("19"=19,"17-20"=17:20)
flow_rows <- expand.grid(group=names(groups),interval=1:3,stringsAsFactors=FALSE)
flow_table <- do.call(rbind,lapply(seq_len(nrow(flow_rows)),function(i) {
  s <- flow_rows[i,]
  cbind(s,flow(a[a$q==s$interval,],groups[[s$group]]))
}))
save_result(flow_table,"flujos_contables.csv")

# Holm corrections for two outcomes within a comparison group and for all four tests.
primary <- subset(results, domain=="all" & weighted & adjustment=="none" & baseline %in% c("16-18","20-22"))
primary$p_pointwise <- 2*pnorm(-abs(primary$gap_pp/primary$se_pp))
primary$p_holm_within_baseline <- ave(primary$p_pointwise,primary$baseline,FUN=function(p) p.adjust(p,"holm"))
primary$p_holm_both_baselines <- p.adjust(primary$p_pointwise,"holm")
save_result(primary, "multiplicidad_crecimiento_locadores.csv")
a$more_locators_flat <- as.numeric(a$next_size==a$salaried & a$next_loc>a$locators)
strict <- contrast(a,20:22,"more_locators_flat",TRUE,FALSE)
save_result(strict, "locadores_planilla_igual_19_20a22.csv")

d <- subset(a,salaried %in% 19:22)
d$at19 <- as.numeric(d$salaried==19)
y <- d$more_locators_without_growth
w <- d$weight
sums <- cbind(den19=w*d$at19,den_ref=w*(1-d$at19),num19=w*y*d$at19,num_ref=w*y*(1-d$at19))
by_firm <- rowsum(sums,d$firm)
remain <- sweep(-by_firm,2,colSums(sums),"+")
deleted_gap <- 100*(remain[,"num19"]/remain[,"den19"] - remain[,"num_ref"]/remain[,"den_ref"])
influence <- data.frame(firms_event_19=sum(by_firm[,"num19"]>0),firms_event_ref=sum(by_firm[,"num_ref"]>0),
                        min_deleted_gap=min(deleted_gap),max_deleted_gap=max(deleted_gap))
save_result(influence,"influencia_locadores_19_20a22.csv")

# Non-reporting months can resemble zero employment. These sensitivities
# condition on realized 2019 paths, so they are not replacements for the main
# population or an adjustment that recovers a firm's missing employment.
n_ids <- length(unique(panel$firm))
stopifnot(nrow(panel)==4L*n_ids, !anyNA(panel$salaried))
panel <- panel[order(panel$firm,panel$q),]
salary <- matrix(panel$salaried,ncol=4,byrow=TRUE,
                 dimnames=list(unique(panel$firm),paste0("q",1:4)))
positive_all <- rowSums(salary>0)==4
q1_only <- salary[,1]>0 & rowSums(salary[,-1,drop=FALSE]>0)==0
checks <- list(complete=a, positive_all_four=a[a$firm %in% rownames(salary)[positive_all],],
               exclude_q1_only=a[!a$firm %in% rownames(salary)[q1_only],])
check_settings <- expand.grid(domain=names(checks),baseline=c("16-18","20-22"),
                              outcome=c("growth","more_locators_without_growth"),stringsAsFactors=FALSE)
quality <- do.call(rbind,lapply(seq_len(nrow(check_settings)),function(i) {
  s <- check_settings[i,]; z <- checks[[s$domain]]
  cbind(s, firms_domain=length(unique(z$firm)), contrast(z,starts[[s$baseline]],s$outcome,TRUE,FALSE))
}))
quality$p_pointwise <- 2*pnorm(-abs(quality$gap_pp/quality$se_pp))
quality$p_holm_both_outcomes <- ave(quality$p_pointwise,interaction(quality$domain,quality$baseline),
                                     FUN=function(p)p.adjust(p,"holm"))
quality$p_holm_both_baselines <- ave(quality$p_pointwise,interaction(quality$domain,quality$outcome),
                                      FUN=function(p)p.adjust(p,"holm"))
quality$p_holm_four <- ave(quality$p_pointwise,quality$domain,FUN=function(p)p.adjust(p,"holm"))
save_result(quality, "sensibilidad_actividad_trimestral.csv")
