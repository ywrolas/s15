# Base R only. In RStudio: set working directory to this project's root, then source("analysis.R").
# This is an independent implementation of the scoring and analysis, not a wrapper of Python.
options(stringsAsFactors = FALSE)
dir.create("results", showWarnings=FALSE)
d <- read.csv("data/study_spots.csv", fileEncoding="UTF-8-BOM",
              colClasses="character", na.strings="", check.names=FALSE)
features <- c("quiet","bright","cozy","discussion")
stopifnot(nrow(d)==50, length(unique(d$area))==12,
          !anyDuplicated(d$id), !anyDuplicated(d$name))
for (f in features) stopifnot(all(is.na(d[[f]]) | d[[f]] %in% c("0","1")))
weekday <- as.numeric(d$cost_weekday)
weekend <- as.numeric(d$cost_weekend)
stopifnot(all(weekday>=0 | is.na(weekday)),all(weekend>=0 | is.na(weekend)))
x <- as.matrix(data.frame(lapply(d[features], as.numeric)))
colnames(x) <- features
known <- !is.na(x)
x[is.na(x)] <- 0
score <- function(w) {
  if (sum(w)<=0) return(rep(NA_real_,nrow(d)))
  as.numeric(100*(x %*% w)/sum(w))
}
coverage <- function(w) as.numeric(100*(known %*% w)/sum(w))
# Cross-check: Python generated score_reference.csv from the same frozen CSV.
if (file.exists("results/score_reference.csv")) {
  ref <- read.csv("results/score_reference.csv")
  stopifnot(identical(d$id,ref$id),
            isTRUE(all.equal(score(c(5,2,2,0)),ref$quiet_score,tolerance=1e-8)),
            isTRUE(all.equal(coverage(c(5,2,2,0)),ref$quiet_coverage,tolerance=1e-8)))
  cat("Python/R cross-check passed\n")
}
# 1. Description: sample counts and reference costs, using complete values only.
groups <- split(seq_len(nrow(d)), d$area)
summary <- do.call(rbind,lapply(names(groups),function(a){
  i <- groups[[a]]
  data.frame(area=a,n=length(i),free=sum(weekday[i]==0,na.rm=TRUE),
    known_price=sum(!is.na(weekday[i])),
    median_reference_cost=if(all(is.na(weekday[i]))) NA_real_ else median(weekday[i],na.rm=TRUE))
}))
write.csv(summary,"results/area_summary.csv",row.names=FALSE,fileEncoding="UTF-8")
missing <- data.frame(field=c("cost_weekday","cost_weekend","wifi","outlet","cat","dog",features),
  unknown=sapply(c("cost_weekday","cost_weekend","wifi","outlet","cat","dog",features),
    function(k)sum(is.na(d[[k]]) | d[[k]]=="未知",na.rm=TRUE)))
write.csv(missing,"results/missingness.csv",row.names=FALSE)
# 2. Baseline comparison: same weekday budget and known Wi-Fi constraint.
eligible <- which(!is.na(weekday) & weekday<=250 & d$wifi=="是")
stopifnot(length(eligible)>0)
equal <- score(c(1,1,1,1))
quiet <- score(c(5,2,2,0))
discussion <- score(c(0,1,2,5))
rank_order <- function(s,w) {
  c <- coverage(w)
  eligible[order(-s[eligible],-c[eligible],weekday[eligible],d$id[eligible])]
}
base_order <- rank_order(equal,c(1,1,1,1))
quiet_order <- rank_order(quiet,c(5,2,2,0))
discussion_order <- rank_order(discussion,c(0,1,2,5))
comparison <- data.frame(id=d$id[eligible],name=d$name[eligible],
  equal_weight=equal[eligible], quiet_priority=quiet[eligible],discussion_priority=discussion[eligible],
  quiet_coverage=coverage(c(5,2,2,0))[eligible],
  baseline_rank=match(eligible,base_order),quiet_rank=match(eligible,quiet_order),
  discussion_rank=match(eligible,discussion_order))
comparison <- comparison[order(comparison$quiet_rank),]
write.csv(comparison,"results/score_comparison.csv",row.names=FALSE,fileEncoding="UTF-8")
cat("Eligible places:",length(eligible),"\n")
cat("Overlap in top 5 (equal vs quiet):",length(intersect(head(base_order,5),head(quiet_order,5))),"\n")
# 3. Sensitivity analysis: 1000 random nonnegative weight profiles.
# For exact ties, allocate one win equally across co-winners, avoiding ID bias.
set.seed(115)
B <- 1000
wins <- numeric(nrow(d))
for (b in seq_len(B)) {
  w <- rexp(4); w <- w/sum(w)
  z <- score(w)
  best <- max(z[eligible])
  tied <- eligible[abs(z[eligible]-best)<1e-9]
  wins[tied] <- wins[tied]+1/length(tied)
}
sensitivity <- data.frame(id=d$id[eligible],name=d$name[eligible],
    top_score_share=wins[eligible]/B)
sensitivity <- sensitivity[order(-sensitivity$top_score_share,sensitivity$id),]
stopifnot(abs(sum(sensitivity$top_score_share)-1)<1e-8)
write.csv(sensitivity,"results/weight_sensitivity.csv",row.names=FALSE,fileEncoding="UTF-8")
# Use ASCII IDs on PNG figures to avoid fonts missing on different platforms.
# Name lookup is in the CSV.
png("results/score_comparison.png",width=1100,height=700,res=120)
top <- head(quiet_order,10)
barplot(rbind(equal[top],quiet[top],discussion[top]),beside=TRUE,names.arg=d$id[top],
  col=c("#a8aea1","#58764c","#ce9e78"),ylim=c(0,125),main="Preference scores: top 10 of quiet scenario",
  ylab="Evidence score (0-100)",legend.text=c("Equal","Quiet","Discussion"),args.legend=list(x="top",bty="n"))
dev.off()
png("results/weight_sensitivity.png",width=1100,height=700,res=120)
top2 <- head(sensitivity,10)
barplot(top2$top_score_share,names.arg=top2$id,col="#77926d",main="Weight sensitivity: share of top score",
        ylab="Fraction of 1,000 random weight settings",ylim=c(0,1))
dev.off()
writeLines(c(paste("R analysis run:",Sys.time()),capture.output(sessionInfo())),"results/R_session.txt")
print(summary)
print(head(comparison,10))
print(head(sensitivity,10))
cat("Complete. Results are saved under results/. These are sample descriptions, not citywide inference.\n")
