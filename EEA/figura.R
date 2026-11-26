# Rscript figura.R output_directory
out <- commandArgs(trailingOnly=TRUE)[1]
d <- subset(read.csv(file.path(out,"celdas.csv")),sample=="origins")
g <- subset(read.csv(file.path(out,"multiplicidad_crecimiento_locadores.csv")),domain=="all")
pdf(file.path(out,"Concentracion_y_crecimiento_2019.pdf"),width=8.55,height=8.65,
    family="Helvetica",useDingbats=FALSE)
layout(matrix(1:2,2),heights=c(1.24,1))
par(oma=c(3.2,0.35,3.7,0.3),mar=c(3.6,5.7,2.4,1.2),las=1,fg="#263944",col.axis="#344a55")
base <- subset(d,spec=="baseline" & size>=13 & size<=28)
cols <- c(baseline="#126b67",level="#426494",quartic="#a95920")
plot(0,type="n",xlim=c(12.5,28.5),ylim=c(0,max(base$obs)*1.11),axes=FALSE,xlab="",ylab="",xaxs="i",yaxs="i")
usr <- par("usr"); rect(16.5,0,20.5,usr[4],col="#e2f0ec",border=NA)
abline(h=axTicks(2),col="#e7e9e8",lwd=.7)
rect(base$size-.31,0,base$size+.31,base$obs,col="#aebac3",border=NA)
for (i in seq_along(cols)) {
  a <- subset(d,spec==names(cols)[i] & size>=13 & size<=28)
  lines(a$size,a$fitted,col=cols[i],lwd=1.75,lty=i)
}
axis(1,at=13:28,tck=-.025,cex.axis=.88,lwd=0,lwd.ticks=.6,mgp=c(2,.4,0))
axis(2,tick=FALSE,cex.axis=.83,mgp=c(2,.3,0))
mtext("Asalariados en el trimestre de partida",1,line=2.1,cex=.88)
mtext("Empresas ponderadas",2,line=4.2,las=0,cex=.88)
title(main="Empresas observadas y esperadas por tamaño",adj=0,cex.main=1.08,line=.8)
legend("topright",legend=c("Observadas","Tendencia principal","Tamaño en niveles","Tendencia cuártica"),
     col=c("#aebac3",cols),lty=c(NA,1,2,3),lwd=c(NA,1.75,1.75,1.75),pch=c(15,NA,NA,NA),
     pt.cex=1.5,bty="n",text.col="#31444f",cex=.76)
par(mar=c(3.2,14.1,2.4,1.2))
g <- g[order(match(g$outcome,c("growth","more_locators_without_growth")),match(g$baseline,c("16-18","20-22"))),]
ys <- c(4.8,3.9,2.3,1.4)
plot(0,type="n",xlim=c(-8,10),ylim=c(.9,5.25),axes=FALSE,xlab="",ylab="",xaxs="i")
abline(v=seq(-5,10,5),col="#e2e6e7",lwd=.8)
abline(v=0,col="#6c7c82",lty=2)
axis(1,at=seq(-5,10,5),tck=-.025,cex.axis=.86,lwd=0,lwd.ticks=.6,mgp=c(2,.4,0))
axis(2,at=ys,labels=c("Planilla: 19 frente a 16-18","Planilla: 19 frente a 20-22",
                       "Locadores: 19 frente a 16-18","Locadores: 19 frente a 20-22"),
     tick=FALSE,cex.axis=.85)
cc <- rep(c("#126b67","#a95920"),each=2)
segments(g$lo95,ys,g$hi95,ys,col=cc,lwd=2); points(g$gap_pp,ys,pch=16,cex=1.02,col=cc)
title(main="Brechas al trimestre siguiente",adj=0,cex.main=1.08,line=.8)
mtext("Diferencia en probabilidad (puntos porcentuales)",1,line=2.0,cex=.89)
mtext("El empleo alrededor de 20 trabajadores",outer=TRUE,side=3,line=1.7,font=2,cex=1.32)
mtext("Perú, 2019. Los mismos 14 formularios en ambos gráficos.",outer=TRUE,side=3,line=.3,cex=.9)
mtext("Arriba: promedio de firmas en T1-T3. Las tendencias se ajustan fuera de 17-24. Abajo: IC individuales de 95%, agrupados por empresa.",
      outer=TRUE,side=1,line=1.05,cex=.70)
mtext("Planilla mide crecimiento neto. Locadores mide un aumento con planilla igual o menor. Fuente: cálculos con la EEA 2020, INEI.",
      outer=TRUE,side=1,line=2.05,cex=.70)
invisible(dev.off())
