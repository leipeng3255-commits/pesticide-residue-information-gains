# Run with Rscript --vanilla draw.R, with data/ beside this script.
library(ggplot2)
library(ragg)
library(svglite)

theme_cns <- theme_bw(base_size = 8, base_family = "Arial") +
  theme(
    axis.title = element_text(size = 8),
    axis.text = element_text(size = 7, color = "#333333"),
    legend.title = element_text(size = 8, face = "bold"),
    legend.text = element_text(size = 7),
    strip.text = element_text(size = 8, face = "bold"),
    panel.grid = element_blank(),
    legend.background = element_blank(),
    legend.key = element_blank()
  )

# Fieldstone palette. Colour always marks origin, not year or food.
sea <- "#006D70"
rust <- "#B64422"
ink <- "#162E38"
navy <- "#213F55"
muted <- "#465C65"
steel <- "#85949B"
grid <- "#D7DFE1"
pale <- "#EDF1F2"
font <- intersect(c("Helvetica Neue", "Arial", "Liberation Sans", "DejaVu Sans"),
                  systemfonts::system_fonts()$family)[1]
stopifnot(!is.na(font))
width <- 157
script <- sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE))

if (length(script) && !file.exists(script)) script <- gsub("~+~", " ", script, fixed = TRUE)
root <- if (length(script)) dirname(normalizePath(script)) else getwd()
archive <- file.exists(file.path(root, "SHA256_MANIFEST.csv"))
out <- if (archive) file.path(root, "build", "paper") else file.path(root, "output")
dir.create(out, recursive = TRUE, showWarnings = FALSE)
csv_paths <- list.files(file.path(root, "data"), pattern = "^[^._].*\\.csv$",
                        recursive = TRUE, full.names = TRUE)
read_input <- function(name) {
  path <- csv_paths[basename(csv_paths) == paste0(name, ".csv")]
  if (length(path) != 1) stop("Expected exactly one input for ", name)
  read.csv(path, check.names = FALSE,
           colClasses = "character", na.strings = NULL, fileEncoding = "UTF-8")
}
save_data <- function(df, name) {
  write.csv(df, file.path(out, paste0(name, ".csv")), row.names = FALSE, fileEncoding = "UTF-8")
}
num <- function(x) as.numeric(x)
pretty_n <- function(x) formatC(x, format = "d", big.mark = ",")
gap <- function(x) sprintf("%+.2f", x)
signed <- function(x) sub("^-", "\u2212", gap(x))
unit <- "\u00b5g kg\u207b\u00b9"
colour <- function(d) ifelse(d > 0, sea, ifelse(d < 0, rust, steel))
interval <- function(lo, hi) sprintf("[%.2f, %.2f]", lo, hi)
range_name <- function(lo, hi) ifelse(lo > 0, "Domestic", ifelse(hi < 0, "Imports", "Unclear"))

# All plot positions below are in mm at the output size. Quartz avoids an
# XQuartz dependency on macOS; Cairo is used on other systems.
export <- function(p, n, h) {
  path <- file.path(out, paste0("Fig", n))
  if (isTRUE(capabilities("aqua"))) {
    quartz(type = "pdf", file = paste0(path, ".pdf"), width = width / 25.4,
           height = h / 25.4, family = font, bg = "white")
  } else {
    cairo_pdf(paste0(path, ".pdf"), width / 25.4, h / 25.4, family = font, bg = "white")
  }
  print(p)
  dev.off()
  svglite(paste0(path, ".svg"), width = width / 25.4, height = h / 25.4, bg = "white")
  print(p)
  dev.off()
  agg_png(paste0(path, ".png"), width = width, height = h, units = "mm", res = 300)
  print(p)
  dev.off()
  agg_tiff(paste0(path, ".tiff"), width = width, height = h, units = "mm",
           res = 600, compression = "lzw", background = "white")
  print(p)
  dev.off()
  message("Fig. ", n, ": ", width, " x ", h, " mm")
}
canvas <- function(h) {
  ggplot() +
    coord_cartesian(xlim = c(0, width), ylim = c(0, h), expand = FALSE) +
    theme_cns + theme_void(base_family = font) +
    theme(plot.margin = margin(0, 0, 0, 0), plot.background = element_rect(fill = "white", colour = NA))
}
txt <- function(x, y, s, size = 8, col = ink, adj = .5, bold = FALSE) {
  annotate("text", x = x, y = y, label = s, family = font, hjust = adj, colour = col,
           size = size, size.unit = "pt", fontface = if (bold) "bold" else "plain")
}
seg <- function(x, x2, y, y2 = y, col = grid, lw = .23) {
  annotate("segment", x = x, xend = x2, y = y, yend = y2, colour = col, linewidth = lw)
}
pt <- function(x, y, col, shape = 16, size = 2.25, fill = col) {
  annotate("point", x = x, y = y, shape = shape, size = size, colour = col, fill = fill, stroke = .49)
}
block <- function(x1, x2, y1, y2, fill) {
  annotate("rect", xmin = pmin(x1, x2), xmax = pmax(x1, x2), ymin = y1, ymax = y2, fill = fill)
}
poly <- function(x, y, fill) {
  geom_polygon(data = data.frame(x, y), aes(x, y), fill = fill)
}
bar <- function(x1, x2, y, col, h = 2.6) block(x1, x2, y-h/2, y+h/2, col)
range_bar <- function(lo, hi, y, col, h = 2.4) {
  list(bar(lo, hi, y, col, h),
       seg(lo, lo, y-h*.68, y+h*.68, col, .32), seg(hi, hi, y-h*.68, y+h*.68, col, .32))
}
letter <- function(x, y, label) txt(x, y, label, 12.2, ink, 0, TRUE)
tick <- function(x) sub("^-", "\u2212", as.character(x))
nums <- function(x) sub("^-", "\u2212", sprintf("%.2f", x))
rule <- function(x1, x2, y, col = grid) seg(x1, x2, y, col = col, lw = .24)
writeLines(c(paste("Font:", font),capture.output(sessionInfo())), file.path(out, "sessionInfo.txt"))

# Survey denominators. The two percentages are conditional on different sets.
s <- read_input("figure1E")
survey <- c("US 2023", "US 2024", "Europe 2024")
stopifnot(identical(s$release, c("PDP2023", "PDP2024", "EFSA2024V2")))
complete <- num(s$finite)
neither <- num(s$both_all_nd)
detected <- num(s$other_finite)
known <- num(s$baseline_finite_signed)
stopifnot(all(complete == neither + detected), all(known == num(s$finite_positive) + num(s$finite_negative)))
incomplete <- num(s$open_reference)
clear_open <- num(s$baseline_open_signed)
stopifnot(all(complete + incomplete == num(s$eligible)), all(clear_open <= incomplete))
save_data(data.frame(survey, eligible = num(s$eligible), complete, clear_complete = known,
                     incomplete, clear_incomplete = clear_open, clear_total = known + clear_open), "Table1")
save_data(data.frame(survey, neither, complete, detected, known,
                     unclear = detected - known, domestic_higher = s$finite_positive,
                     imports_higher = s$finite_negative, neither_pct = 100 * neither / complete,
                     known_pct = 100 * known / detected), "Fig1_survey")

# US blackberry comparisons. Use the full intersection.
names_us <- c(B22 = "Cyprodinil", AKG = "Fluopyram", B80 = "Acetamiprid", B75 = "Boscalid",
              "626" = "Iprodione", B48 = "Azoxystrobin", "930" = "Bifenthrin",
              "597" = "Cypermethrin", B41 = "Fenhexamid", B10 = "Hexythiazox",
              "967" = "Imidacloprid", "607" = "Metalaxyl/mefenoxam",
              "170" = "Methamidophos", "624" = "Tetrahydrophthalimide")
us <- lapply(2023:2024, function(yr) read_input(paste0("PDP", yr, "_baseline_signed_tipping")))
# Count shared clear residues in every food/form, including one-sided results.
keys <- c("commodity", "form", "analyte")
stopifnot(all(vapply(us, function(z) !anyDuplicated(z[keys]) && all(abs(num(z$direction)) == 1), logical(1))))
shared <- merge(us[[1]][keys], us[[2]][keys], by = keys)
counts <- with(shared, table(paste(commodity, form)))
stopifnot(counts["BK FR"] == 14, max(counts[names(counts) != "BK FR"]) < counts["BK FR"])
bk <- lapply(us, function(z) subset(z, commodity == "BK" & form == "FR"))
codes <- names(names_us)
stopifnot(setequal(intersect(bk[[1]]$analyte, bk[[2]]$analyte), codes),
          all(sapply(bk, function(a) !anyDuplicated(a$analyte))))
bk <- lapply(bk, function(a) a[match(codes, a$analyte), ])
diffs <- sapply(bk, function(a) num(a$direction) * 1000 * num(a$baseline_margin_mg_kg))
stopifnot(all(is.finite(diffs)), all(abs(diffs) < 70),
          identical(codes[diffs[,1] * diffs[,2] < 0], c("B80", "B75", "626")))
save_data(data.frame(code = codes, residue = unname(names_us), gap_2023 = diffs[,1],
                     gap_2024 = diffs[,2]), "Fig3_blackberries")

# A zero direction is an unresolved comparison, not a zero concentration.
levels_pct <- c(0, 5, 10, 20, 50)
fields <- c("direction_r_0", paste0("direction_r_0p", sprintf("%02d", levels_pct[-1])))
flags <- lapply(bk, function(a) sapply(a[fields], num))
both <- colSums(flags[[1]] != 0 & flags[[2]] != 0)
stopifnot(all(both == c(14, 12, 10, 8, 4)))
for (j in 1:2) {
  a <- flags[[j]]
  stopifnot(all(a == 0 | a == sign(diffs[,j])), all(abs(a[,2:5]) <= abs(a[,1:4])))
}
save_data(do.call(rbind, lapply(1:2, function(j) {
  data.frame(year = 2022 + j, code = codes, residue = unname(names_us),
             variation_pct = rep(levels_pct, each = 14), direction = as.vector(flags[[j]]))
})), "Fig3_blackberry_variation")

# UK ranges, Table 2 and Table S1. Endpoints are stored as exact fractions.
uk_all <- read_input("tableS17b_intervals")
uk <- subset(uk_all, stress == "0")
candidates <- read_input("tableS17a_candidates")
key_uk <- c("unit","chemical","n_uk","n_ec")
stopifnot(nrow(candidates)==138, length(unique(candidates$unit))==6,
          sum(candidates$status=="PASS")==16,
          nrow(merge(uk, subset(candidates,status=="PASS"),by=key_uk))==16)
stopifnot(nrow(uk) == 16, !anyDuplicated(uk[c("unit", "chemical")]))
uk$year <- substr(uk$unit, 3, 6)
uk$crop <- c(aubergine = "Aubergines", broccoli = "Broccoli", pepper = "Sweet peppers")[
  sub("_development$", "", sub("^UK[0-9]+_GB_", "", uk$unit))]
uk$label <- sub(" \\(.*", "", uk$chemical)
uk$label <- sub("-al$", "-Al", paste0(toupper(substr(uk$label, 1, 1)), substring(uk$label, 2)))
fraction <- function(x) {
  vapply(strsplit(x, "/", fixed = TRUE), function(ab) {
    if (length(ab) == 1) num(ab) else num(ab[1]) / num(ab[2])
  }, numeric(1))
}
for (k in c("table_a", "audited_summary", "linked")) {
  for (side in c("lower", "upper")) {
    key <- paste(k, side, sep = "_")
    exact <- fraction(uk[[paste0(key, "_exact")]])
    stopifnot(all(abs(num(uk[[key]]) - exact) < 1e-12))
    uk[[key]] <- 1000 * exact
  }
  uk[[k]] <- interval(uk[[paste0(k, "_lower")]], uk[[paste0(k, "_upper")]])
}
aub <- uk$unit == "UK2021_GB_aubergine"
stopifnot(sum(aub) == 4, sum(uk$linked_lower > 0) == 5,
          sum(uk$audited_summary_lower > 0) == 4, all(uk$linked_upper >= uk$linked_lower),
          all(uk$linked_lower >= uk$audited_summary_lower), all(uk$linked_upper <= uk$audited_summary_upper))
save_data(with(uk[aub, ], data.frame(residue = ifelse(label == "Flonicamid", "Flonicamid (sum)", label),
          basic = table_a, detailed = audited_summary, linked)), "Table2")
save_data(with(uk[!aub, ], data.frame(crop = paste(year, crop), samples = paste(n_uk, "/", n_ec),
          residue = label, detailed = audited_summary, linked)), "TableS1")
big <- pmax(abs(uk$audited_summary_lower), abs(uk$audited_summary_upper)) > 20
stopifnot(sum(big) == 4)
uk <- uk[order(big, seq_len(nrow(uk))), ]
save_data(uk[c("year","crop","chemical","n_uk","n_ec","audited_summary_lower",
               "audited_summary_upper","linked_lower","linked_upper")], "Fig2_UK_all")

# European survey pairs. Labels use both EFSA strategy and programme.
ef <- read_input("EFSA_trace_dictionary")
labs <- read_input("EFSA_labels")
lookup <- setNames(labs[["Name in Table S2"]], labs$Code)
countries <- c(PL = "Poland", GR = "Greece", DE = "Germany")
program <- c(ST10A_K005A = "National", ST10A_K018A = "Combined",
             ST20A_K005A = "Selective", ST10A_K009A = "EU-coordinated")
e <- do.call(rbind, lapply(c("a", "b"), function(side) {
  field <- function(key) ef[[paste(side, key, sep = "_")]]
  code <- paste(ef[[paste0("strategy_", side)]], ef[[paste0("programme_", side)]], sep = "_")
  data.frame(trace = ef$trace, country = unname(countries[ef$sampling_country]),
             food = unname(lookup[ef$matrix]), residue = unname(lookup[ef$residue_definition]),
             survey = unname(program[code]), samples = paste(field("domestic_n"), "/", field("imported_n")),
             lower = 1000 * num(field("difference_lower")), upper = 1000 * num(field("difference_upper")),
             direction = num(field("direction")))
}))
e <- e[order(e$trace), ]
e$higher <- range_name(e$lower, e$upper)
stopifnot(nrow(e) == 10, !anyNA(e), all(e$lower <= e$upper), all(e$direction == sign(e$lower)),
          all(sign(e$upper) == e$direction), all(tapply(e$direction, e$trace, sum) == 0),
          all(abs(e$lower) <= 80 & abs(e$upper) <= 80))
save_data(e, "Fig3_Europe_ranges")
save_data(with(e, data.frame(crop = paste(country, food), residue, survey, samples,
              difference = interval(lower, upper), higher)), "TableS2")


# Reconstruct the denominators before drawing. This is a single fixed
# withholding exercise, not the average of alternative masking schemes.
mask <- read_input("figure1H")
stopifnot(identical(mask$release, s$release), all(num(mask$finite_determinate)==known))
lost <- num(mask$recoverable)
remain <- num(mask$initial_determinate)
testable <- remain + lost
stopifnot(all(known-testable==complete-num(mask$maskable)),
          all(known-testable==c(0,0,1)), all(testable==c(55,53,489)))
save_data(data.frame(survey, known, testable, lost, remain,
                     pct_lost=100*lost/testable), "Fig2_omitted_limits")
which_group <- read_input("figure2H")
orders <- c("hash","origin1_first","origin2_first")
which_group <- which_group[order(match(which_group$release,s$release),match(which_group$scenario,orders)),]
stopifnot(all(which_group$scenario==rep(orders,3)),all(which_group$release==rep(s$release,each=3)),
          all(num(which_group$maskable)==rep(num(mask$maskable),each=3)))
affected <- num(which_group$recoverable)
pool <- num(which_group$baseline)+affected
stopifnot(all(pool==rep(testable,each=3)),all(affected[which_group$scenario=="hash"]==lost))
save_data(data.frame(survey=rep(survey,each=3), priority=which_group$scenario,
                     affected,pool,percent=100*affected/pool),"FigS1_group_choice")

sign_cols <- c("table_a_sign","audited_summary_sign","linked_sign")
classified <- sapply(uk[sign_cols], num)
stopifnot(all(classified %in% 0:1), all(classified[,1]<=classified[,2]),
          all(classified[,2]<=classified[,3]))
stage <- colSums(classified)
stopifnot(all(stage==3:5), all(uk$label[classified[,1]==1]=="Flonicamid"),
          uk$label[classified[,2]>classified[,1]]=="Spirotetramat",
          uk$label[classified[,3]>classified[,2]]=="Chlorate")
save_data(cbind(uk[c("unit","chemical")],as.data.frame(classified)), "Fig2_UK_status")
case_rows <- subset(uk_all, num(stress_pct) %in% c(0,5) &
  ((unit=="UK2021_GB_aubergine" & chemical=="chlorate") |
   (unit=="UK2024_GB_broccoli_development" & chemical=="spirotetramat (partial sum)")))
cases <- do.call(rbind,lapply(c("audited_summary","linked"),function(method) {
  endpoint <- function(side) 1000*fraction(case_rows[[paste(method,side,"exact",sep="_")]])
  data.frame(case_rows[c("unit","chemical","n_uk","n_ec","stress_pct")],method,
             lo=endpoint("lower"),hi=endpoint("upper"))
}))
cases <- cases[order(cases$unit,num(cases$stress_pct),cases$method),]
stopifnot(nrow(cases)==8, all(cases$lo> -8 & cases$hi<22),
          all((cases$lo>0)==c(FALSE,TRUE,FALSE,FALSE,TRUE,TRUE,FALSE,TRUE)))
save_data(cases,"Fig2_UK_cases")

# Match pairs at the original criterion and verify the five labelled examples.
matches <- read_input("matched_keys")
key <- c("sampling_country","matrix","base_food","processing","processed","residue_definition",
         "strategy_a","programme_a","strategy_b","programme_b")
stopifnot(!anyDuplicated(matches[key]),all(matches$a_finite=="True" & matches$b_finite=="True"))
a <- num(matches$a_direction)
b <- num(matches$b_direction)
eu <- c(neither=sum(a==0 & b==0),only_one=sum((a==0)!=(b==0)),
        same=sum(a*b>0),opposite=sum(a*b<0))
stopifnot(all(eu==c(2588,51,38,5)), sum(eu)==nrow(matches),
          sum(a==1 & b==1)==19, sum(a==-1 & b==-1)==19)
paired <- merge(matches[a*b<0,],ef,by=key)
stopifnot(nrow(paired)==5,all(paired$a_direction.x==paired$a_direction.y),
          all(paired$b_direction.x==paired$b_direction.y))
save_data(data.frame(outcome=names(eu),pairs=unname(eu)), "Fig3_pair_counts")
outcomes <- c(sum(a==-1 & b==-1),sum(a==1 & b==1),sum(a*b<0))
save_data(data.frame(result=c("Imports higher twice","Domestic higher twice","Opposite"),
                     pairs=outcomes),"Fig3_both_clear")
eu_stress <- read_input("tableS15a_efsa_common_support_stress")
eu_totals <- do.call(rbind,lapply(levels_pct,function(v) {
  r <- subset(eu_stress, abs(num(relative_error)*100-v)<1e-8)
  stopifnot(nrow(r)==6,sum(num(r$shared_finite))==sum(eu))
  counts <- colSums(sapply(r[c("neither_signed","only_one_signed","both_same","both_opposite")],num))
  stopifnot(sum(counts)==sum(eu))
  data.frame(variation_pct=v,as.data.frame(as.list(counts)))
}))
stopifnot(all(unlist(eu_totals[1,-1])==eu))
save_data(eu_totals,"Fig3_pair_variation")

# Identify the pairs still pointing in opposite directions, not just their count.
ef_gaps <- read_input("EFSA2024V2_baseline_signed_tipping")
pair_flags <- lapply(c("a","b"),function(side) {
  join <- key[1:6]
  map <- data.frame(ef[join], sampling_strategy=ef[[paste0("strategy_",side)]],
                    programme=ef[[paste0("programme_",side)]],trace=ef$trace)
  f <- merge(map,ef_gaps,by=c(join,"sampling_strategy","programme"))
  f <- f[match(ef$trace,f$trace),]
  stopifnot(identical(f$trace,ef$trace),
            all(f$n_domestic==ef[[paste0(side,"_domestic_n")]]),
            all(f$n_imported==ef[[paste0(side,"_imported_n")]]))
  sapply(f[fields],num)
})
opposite <- pair_flags[[1]]*pair_flags[[2]] < 0
stopifnot(all(colSums(opposite)==eu_totals$both_opposite),
          identical(ef$trace[opposite[,5]],"T3"))
save_data(data.frame(trace=ef$trace,residue=unname(lookup[ef$residue_definition]),
          variation_pct=rep(levels_pct,each=nrow(ef)),opposite=as.vector(opposite)),
          "Fig3_Europe_variation")

minima <- read_input("figure1G")
minima <- minima[order(match(minima$release,s$release),num(minima$min_n)),]
all_n <- num(minima$finite)
some_n <- all_n-num(minima$both_all_nd)
decided <- num(minima$finite_determinate)
stopifnot(all(num(minima$min_n)==rep(c(5,10,20),3)),all(decided[num(minima$min_n)==10]==known),
          all(some_n[num(minima$min_n)==10]==detected), all(decided<=some_n))
threshold <- data.frame(survey=rep(survey,each=3),min_n=num(minima$min_n),all_n,some_n,decided,
                        pct_all=100*decided/all_n,pct_any=100*decided/some_n)
save_data(threshold,"FigS1_min_samples")
fixed <- read_input("fixed_scenario_summary")
fixed <- fixed[order(match(fixed$release,s$release),num(fixed$relative_error)),]
retain <- num(fixed$retained_finite_signed)
base <- num(fixed$baseline_finite_signed)
stopifnot(all(base==rep(known,each=5)), all(retain<=base),all(num(fixed$new_signs)==0),
          all(abs(num(fixed$relative_error)*100-rep(levels_pct,3))<1e-8))
for (i in seq_along(survey)) {
  z <- if (i==3) ef_gaps else read_input(paste0(s$release[i],"_baseline_signed_tipping"))
  finite <- subset(z,reference_type=="finite")
  stopifnot(nrow(z)==known[i]+clear_open[i], nrow(finite)==known[i],
            sum(num(finite$direction)>0)==num(s$finite_positive[i]),
            all(colSums(sapply(finite[fields],num)!=0)==retain[(i-1)*5+1:5]))
}
save_data(data.frame(survey=rep(survey,each=5),variation_pct=rep(levels_pct,3),
                     base,retain,pct_retained=100*retain/base),"FigS1_concentration")

pct <- function(x) sprintf("%.1f%%",100*x)
of <- function(x,n) paste(pretty_n(x),"of",pretty_n(n))
subhead <- function(y,tag,title,x=1) list(letter(x,y,tag),txt(x+6,y,title,9.9,ink,0,TRUE))
paper <- "#D9E3E7"

survey_plot <- function() {
  y <- c(78.5,69.2,59.9)
  x <- 30
  w <- 87
  edge <- x + w*neither/complete
  p <- canvas(100) + subhead(96,"a","All comparisons with complete records") +
    txt(x,88.8,"Neither group had a quantified result",8.3,muted,0,TRUE) +
    txt(156,88.8,"At least one quantified result",8.3,navy,1,TRUE) +
    rule(1,156,85.3) + txt(1,y,survey,8.6,ink,0,TRUE) +
    bar(x,edge,y,paper,6.4) + bar(edge,x+w,y,navy,6.4) +
    txt(x+2,y,of(neither,complete),8.25,muted,0) +
    txt(edge-2,y,pct(neither/complete),9.25,ink,1,TRUE) +
    txt(156,y,of(detected,complete),8.65,navy,1,TRUE)
  y <- c(28,17.3,6.6)
  left <- x+w*num(s$finite_negative)/detected
  right <- x+w*(1-num(s$finite_positive)/detected)
  p <- p + subhead(48,"b","Complete comparisons with at least one quantified result") +
    txt(x,40.3,"Imports higher",8.1,rust,0,TRUE) +
    txt(x+w/2,40.3,"Higher average unclear",8.1,muted,.5,TRUE) +
    txt(x+w,40.3,"Domestic higher",8.1,sea,1,TRUE) +
    txt(156,40.3,"Clear difference",8.1,navy,1,TRUE) +
    rule(1,156,36.8) +
    txt(1,y,survey,8.6,ink,0,TRUE) +
    bar(x,left,y,rust,8.3) + bar(left,right,y,paper,8.3) + bar(right,x+w,y,sea,8.3) +
    txt((left+x)/2,y,s$finite_negative,7.35,"white",bold=TRUE) +
    txt((right+x+w)/2,y,s$finite_positive,7.35,"white",bold=TRUE) +
    txt((left+right)/2,y,paste0(pretty_n(detected-known),"  (",pct(1-known/detected),")"),9.7,ink,bold=TRUE) +
    txt(156,y+1.9,pct(known/detected),10.3,navy,1,TRUE) +
    txt(156,y-2.15,of(known,detected),7.75,muted,1)
  export(p,1,100)
}

information <- function() {
  h <- 148
  y <- c(125,115.5,106)
  x <- 30
  mid <- x+74*lost/testable
  p <- canvas(h) +
    subhead(144,"a","Withholding reporting limits for one randomly chosen group") +
    txt(156,144,"Simulation",8.3,muted,1,TRUE) +
    txt(x,135,"Became unclear",8.3,navy,0,TRUE) +
    txt(x+74,135,"Still clear",8.3,muted,1,TRUE) +
    txt(156,135,"Number that became unclear",8.05,muted,1) +
    rule(1,156,131.5) + txt(1,y,survey,8.4,ink,0,TRUE) +
    bar(x,mid,y,paper,6.3) + bar(mid,x+74,y,navy,6.3) +
    txt((x+mid)/2,y,pct(lost/testable),9.2,navy,bold=TRUE) +
    txt((mid+x+74)/2,y,pct(remain/testable),8.4,"white") +
    txt(156,y,of(lost,testable),8.9,navy,1,TRUE) +
    rule(1,156,98.6,steel) +
    subhead(92,"b","Evidence of higher UK averages in the same 16 vegetable comparisons") +
    txt(1,c(83,76.4,69.8),c("Basic summary","Detailed summary","Individual origins"),8.25,ink,0)
  pos <- order(-rowSums(classified),uk$unit,uk$chemical)
  ordered <- classified[pos,]
  save_data(data.frame(column=1:16,uk[pos,c("unit","chemical")],ordered),"Fig2_UK_columns")
  for (j in 1:3) {
    at <- 34+4.17*(0:15)
    p <- p + bar(at-1.68,at+1.68,83-(j-1)*6.6,ifelse(ordered[,j]==1,sea,pale),3.7) +
      txt(104,83-(j-1)*6.6,stage[j],9.8,sea,bold=TRUE)
  }
  p <- p + txt(111,c(83,76.4,69.8),c("Flonicamid in three cases","+ Broccoli: spirotetramat","+ Aubergines: chlorate"),8.05,muted,0) +
    rule(1,156,63,steel) +
    subhead(56,"c","Chlorate in aubergines, 2021") +
    subhead(56,"d","Spirotetramat in broccoli, 2024",81)
  for (j in 1:2) {
    shift <- 80*(j-1)
    g <- cases[(j-1)*4+1:4,]
    to_x <- function(v) shift+45.5+v*1.36
    yy <- c(41.4,34.9,24,17.5)
    t <- c(-5,0,10,20)
    cols <- ifelse(g$lo>0,sea,steel)
    p <- p + txt(shift+1,50.8,paste0(g$n_uk[1]," UK-grown, ",g$n_ec[1]," imported"),7.8,muted,0) +
      txt(shift+1,46.3,"Allowed change",7.85,muted,0) +
      txt(shift+49.8,46.3,"Lower bound and range",7.85,muted) +
      seg(to_x(t),to_x(t),13.7,44,ifelse(t==0,ink,grid),.25) +
      txt(to_x(t),10.4,tick(t),7.3,muted) +
      txt(shift+1,c(38.2,20.8),c("0%","5%"),8,ink,0,TRUE) +
      txt(shift+8,yy,rep(c("Detailed","Origins"),2),7.8,muted,0) +
      range_bar(to_x(g$lo),to_x(g$hi),yy,cols,1.72) +
      txt(shift+32.5,yy,signed(g$lo),7.65,ifelse(g$lo>0,sea,muted),1,TRUE)
  }
  p <- p + txt(78.5,3.1,paste0("UK-grown minus imported average (",unit,")"),8.4,ink)
  export(p,2,h)
}

transfer <- function() {
  h <- 194
  ids <- c(1,2,3,5,4,11,12,7,13,14,6,8,10,9)
  stopifnot(identical(sort(ids),as.numeric(1:14)))
  incomplete_2024 <- bk[[2]]$reference_type == "open"
  stopifnot(identical(codes[incomplete_2024], "597"))
  labels <- paste0(names_us, ifelse(incomplete_2024, "*", ""))
  y <- 167.3-(0:13)*4.9 - rep(c(0,1.3,2.6),c(2,3,9))
  p <- canvas(h) + subhead(190,"a","Fresh blackberries sampled in the US in two consecutive years") +
    txt(1,181.7,"Minimum gap",8.1,muted,0,TRUE) + txt(1,176.8,paste0("between averages (",unit,")"),7.6,muted,0) +
    txt(1,y,labels[ids],8.15,ink,0) +
    rule(1,156,c(173,mean(y[2:3]),mean(y[5:6]))) +
    txt(137.9,181.7,"Clear in both years",8.15,ink,bold=TRUE)
  for (j in 1:2) {
    cx <- c(53.6,95.3)[j]
    m <- diffs[ids,j]
    tip <- cx+.222*m
    p <- p + txt(cx,181.7,2022+j,9.1,ink,bold=TRUE) +
      txt(cx-2.5,176.8,"Imports",7.65,rust,1,TRUE) +
      txt(cx,176.8,"0",7.5,muted) +
      txt(cx+2.5,176.8,"US-grown",7.65,sea,0,TRUE) +
      seg(cx,cx,97,173,steel,.23) +
      bar(cx,tip,y,colour(m),2.48) +
      txt(tip+sign(m)*.96,y,nums(abs(m)),7.6,colour(m),as.numeric(m<0))
  }
  p <- p + seg(117.2,117.2,96.8,183,grid,.24)
  for (j in 2:5) {
    x <- 124.2+(j-2)*9.3
    good <- flags[[1]][ids,j]!=0 & flags[[2]][ids,j]!=0
    p <- p + txt(x,176.8,paste0(levels_pct[j],"%"),7.45,muted) +
      pt(x,y[good],navy,16,1.92) +
      seg(x-.85,x+.85,y[!good],col=steel,lw=.36) +
      txt(x,95.8,both[j],8.55,navy,bold=TRUE)
  }
  p <- p + txt(115,95.8,"Residues",7.6,muted,1) +
    rule(1,156,91.6,steel) +
    subhead(85.8,"b","The same crop and residue in two European surveys, 2024") +
    txt(1,78.7,paste(pretty_n(sum(eu)),"matched comparisons"),8.6,navy,0,TRUE) +
    txt(1,73.7,paste0("Neither survey clear: ",pretty_n(eu[1]),"     Only one clear: ",eu[2]),7.9,muted,0) +
    txt(1,68.6,paste("Both clear:",sum(outcomes)),8.35,ink,0,TRUE)
  xs <- 70+1.99*(seq_len(sum(outcomes))-1)
  p <- p + bar(xs-.81,xs+.81,74.2,rep(c(rust,sea,navy),outcomes),4.35) +
    txt(69.3,79.65,paste(eu[3],"agreed"),8.3,ink,0,TRUE) +
    txt(154.8,79.65,paste(eu[4],"disagreed"),8.3,navy,1,TRUE) +
    txt(69.3,68.6,paste(outcomes[1],"imports higher"),7.65,rust,0,TRUE) +
    txt(107.2,68.6,paste(outcomes[2],"domestic higher"),7.65,sea,0,TRUE) +
    subhead(60.7,"c","The five disagreements") +
    txt(76,60.7,"Imports higher",8.45,rust,bold=TRUE) +
    txt(127,60.7,"Domestic higher",8.45,sea,bold=TRUE)
  imp <- e[e$direction<0,]
  dom <- e[e$direction>0,]
  t <- seq(-80,80,40)
  map <- function(v) 98+.438*v
  yy <- 51.7-(0:4)*9.12
  p <- p + rule(1,156,56.7) +
    rule(1,156,yy[-5]-4.56,pale) +
    seg(98,98,10.4,56.7,ink,.23) +
    txt(1,yy+1.82,paste0(imp$food,", ",imp$country),7.45,muted,0) +
    txt(1,yy-1.74,imp$residue,8.1,ink,0,TRUE) +
    rule(map(-80),map(80),10.4,steel) + seg(map(t),map(t),10.4,11.55,steel,.24) +
    txt(map(t),7.35,tick(t),7.4,muted) +
    txt(98,2.9,paste0("Domestic minus imported average (",unit,")"),8,ink)
  for (r in list(imp,dom)) {
    left <- r$direction[1]<0
    col <- if(left) rust else sea
    xx <- if(left) map(r$lower)-1.75 else map(r$upper)+1.75
    p <- p + range_bar(map(r$lower),map(r$upper),yy,col,1.8) +
      txt(xx,yy+1.7,r$survey,7.65,col,as.numeric(left),TRUE) +
      txt(xx,yy-1.78,paste0(nums(r$lower)," to ",nums(r$upper)),7.5,muted,as.numeric(left))
  }
  export(p,3,h)
}

supplement <- function() {
  # All three panels keep the surveys in the same columns. The two strips
  # in a have different denominators, with explicit scales for each.
  xx <- c(31,74,117)
  head <- function(y) list(txt(xx+19,y,survey,8.95,ink,.5,TRUE),
                            rule(xx,xx+38.5,y-3.15,steel))
  rowcols <- c(steel,navy,steel)
  p <- canvas(184) +
    subhead(180,"a","Clear differences at three minimum sample counts") +
    head(172.5) +
    txt(1,172.5,"Samples per group",7.85,muted,0) +
    txt(1,c(164.8,137.6),c("All complete comparisons","Complete comparisons with a quantified result"),8.55,ink,0,TRUE) +
    txt(156,c(164.8,137.6),c("Bar scale: 0 to 2%","Bar scale: 0 to 30%"),7.7,muted,1) +
    rule(1,156,111.5,steel) +
    subhead(105,"b","Clear differences lost after withholding reporting limits") + head(97.5) +
    txt(1,97.5,"Group chosen first",7.85,muted,0) +
    rule(1,156,66.5,steel) +
    subhead(60,"c","Clear differences retained as measured concentrations varied") +
    head(52.5) + txt(1,52.5,"Share retained",7.85,muted,0) +
    txt(27,c(12,26.3,40.6),c("0%","50%","100%"),7.8,muted,1) +
    txt(1,6.7,"Allowed change",7.85,muted,0)
  for (y0 in c(158.8,131.6)) {
    p <- p + txt(27,y0-(0:2)*6.45,c("5","10","20"),8.2,ink,1)
  }
  yy <- c(88.1,80.7,73.3)
  p <- p + txt(1,yy,c("Random choice","Domestic first","Imports first"),8.05,ink,0)
  for (i in 1:3) {
    x <- xx[i]
    ids <- (i-1)*3+1:3
    for (j in 1:2) {
      den <- if(j==1) all_n[ids] else some_n[ids]
      val <- 100*decided[ids]/den
      y <- c(158.8,131.6)[j]-(0:2)*6.45
      # Leave extra room for European denominators without changing the bar scale.
      pct_x <- x + if (i == 3) 22.3 else 24
      p <- p + bar(x,x+12,y,pale,2.85) + bar(x,x+12*val/c(2,30)[j],y,rowcols,2.85) +
        txt(pct_x,y,sprintf("%.2f%%",val),7.65,ink,1) +
        txt(x+38.5,y,paste0(decided[ids],"/",pretty_n(den)),7.45,muted,1)
    }
    p <- p + bar(x,x+13.6,yy,pale,3.2) + bar(x,x+13.6*affected[ids]/pool[ids],yy,c(navy,steel,steel),3.2) +
      txt(x+24,yy,pct(affected[ids]/pool[ids]),7.75,ink,1) +
      txt(x+38.5,yy,paste0(affected[ids],"/",pool[ids]),7.65,muted,1)
    k <- (i-1)*5 + 1:5
    xpos <- x+2.6+8.3*(0:4)
    ypos <- 12+28.6*retain[k]/base[k]
    p <- p + rule(x,x+38.5,c(12,26.3,40.6)) +
      seg(xpos,xpos,12,ypos,paper,.95) + pt(xpos,ypos,navy,16,2.25) +
      txt(xpos,ypos+3.5,retain[k],7.9,ink,bold=TRUE) +
      txt(xpos,6.7,paste0(levels_pct,"%"),7.65,muted)
  }
  export(p,"S1",184)
}
survey_plot()
information()
transfer()
supplement()
