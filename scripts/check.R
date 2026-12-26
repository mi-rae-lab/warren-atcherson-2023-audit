# Standalone R audit. Use the supplied source directory to bypass both mirrors.
options(warn=2, digits=17)
args <- commandArgs(TRUE)
stopifnot(length(args) %in% 1:2)
source_mode <- length(args)==2L
hits <- function(txt,rx) regmatches(txt,gregexpr(rx,txt,perl=TRUE))[[1]]
one <- function(txt,rx) {
  z <- hits(txt,rx)
  stopifnot(length(z)==1L)
  z
}
strip <- function(x) gsub("<[^>]*>","",x,perl=TRUE)

# Strict, layout-specific readers. Never execute a workbook formula.
table2 <- function(path) {
  x <- paste(readLines(path,encoding="UTF-8",warn=FALSE), collapse="")
  tab <- one(x,'<table-wrap [^>]*id="T2".*?</table-wrap>')
  hdr <- one(tab,"<thead>.*?</thead>")
  stopifnot(identical(strip(hits(hits(hdr,"<tr>.*?</tr>")[1],"<td .*?</td>"))[5:8],
                      c("CNC words","AzBio quiet","AzBio noise","Preference")),
            endsWith(strip(hdr),strrep("pre-post-",4)))
  z <- hits(one(tab,"<tbody>.*?</tbody>"),"<tr>.*?</tr>")
  cells <- t(vapply(z,function(r)strip(hits(r,"<td .*?</td>")),character(12),
                    USE.NAMES=FALSE))
  cells <- gsub(" ","",gsub("\u2212","-",cells[,c(1,5:12)]))
  colnames(cells) <- c("id","cnc1","cnc2","quiet1","quiet2","noise1","noise2","pref1","pref2")
  cells
}
lien <- function(path) {
  member <- function(part) {
    con <- unz(path,paste0("xl/",part,".xml"),"rb")
    on.exit(close(con))
    rawToChar(readBin(con,"raw",1e6))
  }
  ss <- strip(hits(member("sharedStrings"),"<si>.*?</si>"))
  x <- member("worksheets/sheet1")
  row <- function(i) one(x,sprintf('<row r="%d".*?</row>',i))
  cell <- function(r,k) one(r,sprintf('<c r="%s".*?</c>',k))
  val <- function(c)strip(one(c,"<v>[^<]+</v>"))
  shared <- function(r,k)ss[as.integer(val(cell(r,k)))+1]
  fields <- paste0(LETTERS[14:21],31)
  header <- vapply(paste0(LETTERS[14:21],1),function(k)shared(row(1),k),"",USE.NAMES=FALSE)
  stopifnot(identical(header,c("Noise_ES","Noise_Diff","Noise_SD","Noise_N",
                              "Quiet_ES","Quiet_Diff","Quiet_SD","Quiet_N")))
  r <- row(31)
  stopifnot(shared(r,"A31")=="Warren &amp; Atcherson (2023)",
            shared(r,"V31")=="critical difference!",
            grepl("<f>O31/P31</f>",cell(r,"N31"),fixed=TRUE),
            grepl("<f>S31/T31</f>",cell(r,"R31"),fixed=TRUE))
  data.frame(cell=fields,field=header,
             value=vapply(fields,function(k)val(cell(r,k)),"",USE.NAMES=FALSE))
}
if(source_mode) {
  src <- file.path(args[2],c("PMC10101326.1.xml","41598_2025_9610_MOESM1_ESM.xlsx"))
  # Fast file identity check, additional to the release SHA-256 checks.
  stopifnot(identical(unname(tools::md5sum(src)),
                      c("c87ef608bbc348742e7ea01cb9d74b92","d407ac9434af6800aa65eba3f7455628")))
  T2 <- table2(src[1])
  W <- lien(src[2])
}
mirror <- function(f)read.csv(file.path("data",f),colClasses="character",
                              stringsAsFactors=FALSE,check.names=FALSE)
tcopy <- as.matrix(mirror("r_table2.csv"))
wcopy <- mirror("r_lien.csv")
if(source_mode) {
  stopifnot(identical(T2,tcopy),identical(W,wcopy))
} else {
  T2 <- tcopy
  W <- wcopy
}
stopifnot(nrow(T2)==13L, !anyDuplicated(T2[,"id"]),
          all(T2[,2:7] %in% c("o","+","-","x")),all(T2[,8:9] %in% c("++","+","o","-","--")))
A <- read.csv("data/axes.csv")
P <- read.csv("data/points.csv", colClasses=c(baseline="NULL", score="NULL"))
outcomes <- c("CNC","Quiet","Noise")
visits <- c("early","late")
stopifnot(nrow(A)==6,!anyDuplicated(A[c("outcome","visit")]),
          all(A$outcome %in% outcomes),all(A$visit %in% visits),
          all(A$x100>A$x0),all(A$y100<A$y0),
          !anyDuplicated(P[c("outcome","visit","id")]),all(P$id %in% T2[,"id"]),
          all(P$unit=="pct"),all(P$outcome %in% outcomes),all(P$visit %in% visits))
# Keep data in integer hundredths until reporting percent correct.
hundredths <- function(x,a,b)floor((x-a)*1e4/(b-a) + .5 + 1e-9)
Z <- merge(P,A,by=c("outcome","visit"))
Z$B <- with(Z,hundredths(x,x0,x100))
Z$E <- with(Z,hundredths(y,y0,y100))
stopifnot(nrow(Z)==nrow(P),all(Z$B>=0 & Z$B<=1e4),all(Z$E>=0 & Z$E<=1e4))

# Coefficients of product_i(1 + x^(2*r_i)) count all subset sums of doubled
# average ranks. Include both tails as extreme as the observed signed sum.
signed <- function(d) {
  d <- d[d!=0]
  if(!length(d))return(c(p=1,exact=1))
  a <- 2L*rank(abs(d),ties.method="average")
  b <- sum(a[d>0])
  mass <- 1
  for(step in a) {
    pad <- numeric(step)
    mass <- c(mass,pad) + c(pad,mass)
  }
  k <- sum(a)
  exact <- sum(mass[abs(2*(0:k)-k) >= abs(2*b-k)]) / 2^length(a)
  asym <- wilcox.test(d,exact=FALSE,correct=FALSE,alternative="two.sided")$p.value
  c(p=asym,exact=exact)
}
items <- numeric()
add <- function(prefix,x) {
  names(x) <- paste(prefix,names(x),sep=".")
  items <<- c(items,x)
}
contrast <- function(prefix,base,end) {
  stopifnot(length(end)==length(base),length(base)>1L)
  d <- end-base
  add(prefix,c(n=length(base),baseline=mean(base)/100,mean=mean(end)/100,
               change=mean(d)/100,sd=sd(d)/100,dz=mean(d)/sd(d),signed(d)))
}
for(o in outcomes) {
  Y <- Z[Z$outcome==o,]
  at <- function(v)Y[Y$visit==v,c("id","B","E")]
  for(v in visits) {
    y <- at(v)
    tested <- T2[,paste0(tolower(o),match(v,visits))]!="x"
    stopifnot(setequal(y$id,T2[tested,"id"]))
    contrast(paste(o,v,sep="."),y$B,y$E)
  }
  m <- merge(at("early"),at("late"),by="id",suffixes=c("1","2"))
  contrast(paste(o,"shift",sep="."),m$E1,m$E2)
  ft <- friedman.test(as.matrix(m[c("B2","E1","E2")]))
  add(o,c(friedman=unname(ft$statistic),fp=ft$p.value))
}
for(i in seq_along(visits)) {
  plus <- T2[,c(1,3,5)+i]=="+"
  prefer <- T2[,7+i] %in% c("+","++")
  add(paste0("Table.",visits[i]),c(benefit=sum(rowSums(plus)>0),preference=sum(prefer)))
}
for(o in c("Noise","Quiet")) {
  val <- function(s)as.numeric(W$value[W$field==paste(o,s,sep="_")])
  dz <- val("Diff")/val("SD")
  stopifnot(abs(dz-val("ES"))<1e-12,val("N")==sum(Z$outcome==o & Z$visit=="late"))
  pop <- val("N")*(val("SD")^2 + val("Diff")^2)*1e4
  samp <- pop - val("SD")^2 * 1e4
  add(paste0("Lien.",o),c(dz=dz,moment=pop,sampleMoment=samp))
}
stopifnot(length(items)==88L,!anyDuplicated(names(items)),all(is.finite(items)))
write.csv(data.frame(key=names(items),value=unname(items)),args[1],row.names=FALSE,quote=FALSE)
cat(R.version.string,if(source_mode)"source" else "mirror",length(items),"values\n")
