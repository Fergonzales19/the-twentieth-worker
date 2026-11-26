# ¿Las empresas se frenan al llegar a 19 asalariados?
  
**Comprobación para el estudio sobre el umbral de 20 trabajadores en Perú.** Microdatos del INEI, Encuesta Económica Anual 2020 (ejercicio 2019), con una comparación adicional para comercio en 2009. La figura que acompaña esta nota está en `resultados/Concentracion_y_crecimiento_2019.pdf`.

## La concentración en la misma muestra

Se sigue a 10.143 empresas con cuatro promedios trimestrales de asalariados declarados en un cuestionario. Los 14 formularios empresariales pertenecen a 13 sectores. Se suman gerentes asalariados y empleados y obreros permanentes y eventuales. El promedio de los conteos ponderados de T1, T2 y T3 describe los tres trimestres de partida de las transiciones. En ese dominio, la relación observada entre el número de firmas de 17–20 y el de 21–24 es **2,34**. Las tres especificaciones del paper predicen **1,34 a 1,51**. Cada una arroja un intervalo individual de 95% para la razón observada/predicha enteramente superior a uno.

| Magnitud | Tendencia principal | Tamaño en niveles | Tendencia cuártica |
|---|---:|---:|---:|
| Exceso estimado en 17–20 | +54,6% [33,1; 79,6] | +31,4% [13,5; 52,1] | +10,5% [−23,4; 59,4] |
| Exceso estimado exactamente en 19 | +74,6% [38,6; 119,8] | +49,0% [18,7; 87,2] | +27,6% [−15,2; 91,9] |
| Razón 17–20/21–24, observada dividida por predicha | 1,74 [1,39; 2,19] | 1,66 [1,32; 2,08] | 1,55 [1,21; 1,99] |

Los tres ajustes omiten los tamaños 17 a 24 y permiten acumulación en múltiplos de cinco y diez. El principal ajusta una media quasi-Poisson log-lineal en el logaritmo del tamaño para 8–35. El segundo usa el tamaño en niveles para el mismo rango. El tercero ajusta por mínimos cuadrados el logaritmo del conteo a un polinomio de cuarto grado en el tamaño para 8–32. Los intervalos incluyen la incertidumbre al estimar estos ajustes. Se agregan las contribuciones de los trimestres por firma y se centran dentro de la división CIIU. Los intervalos son aproximados y condicionales a cada tendencia. En `densidad.csv`, el campo `relative` expresa el exceso relativo como porcentaje: 74,4 equivale a una razón de 1,744.

El exceso principal en 17–20 ya estaba presente en T1 y se observa con promedios trimestrales. Para las mismas empresas, el exceso principal es 55,2% al reunir los cuatro trimestres y 66,0% al usar los conteos anuales publicados por categoría. En la comprobación pareada, la diferencia es +10,8 puntos [0,2; 21,4]. Los conteos anuales declarados coinciden con el promedio trimestral total redondeado en 7.619 de 10.143 empresas. Las diferencias entre medidas combinan redondeo, forma de reporte y otras discrepancias que el cuestionario público no permite descomponer. Las filas `annual_all_available` incluyen además formularios anuales de otras empresas. No forman parte del contraste pareado.

## Qué pasa al trimestre siguiente

La probabilidad ponderada de ampliar la planilla es 13,53% al partir de 19, 12,65% desde 16–18 y 12,24% desde 20–22. Las brechas de 19 frente a cada referencia son +0,87 puntos [−4,88; +6,63] y +1,29 puntos [−5,46; +8,03]. Un descenso de tres puntos supondría una reducción de aproximadamente 24% respecto de la primera referencia. Ambos intervalos lo admiten. El grupo superior agrupa tamaños sujetos a diferentes obligaciones y puede estar seleccionado por el cruce del umbral. La comparación describe diferencias en el crecimiento neto del promedio declarado de trabajadores.

La probabilidad de sumar locadores mientras la planilla sigue igual o cae es 3,48% desde 19, 1,42% desde 16–18 y 0,85% desde 20–22. La brecha de +2,64 puntos frente al grupo superior tiene un intervalo individual de [0,15; 5,12]. El valor p es 0,038 individual, 0,076 con Holm para los dos grupos de referencia del mismo resultado y 0,151 para dos resultados por dos referencias. Hubo 18 episodios observados en cada lado de esta última comparación. Con la condición más estricta de planilla exactamente constante, la brecha es +1,58 puntos [−0,18; 3,34]. Las estimaciones usan los factores de expansión de la empresa y errores estándar agrupados por firma, con la aproximación de muestreo con reemplazo. El indicador depende de la definición de locador del formulario. Para comercio, el INEI pide reportar prestadores de cuarta categoría presentes en el establecimiento más de 25 horas semanales.

La concentración depende de la distribución inicial y de los movimientos desde y hacia tamaños inferiores y superiores. Una empresa puede aumentar su planilla de 17 a 18 o de 19 a 20 sin salir del grupo 17–20. La tabla de flujos reconstruye las entradas y salidas en las mismas empresas y verifica la identidad contable. Estos datos describen la dotación de asalariados declarada. Un trimestre con dotación estable puede incluir contrataciones y salidas.

Hay 919 empresas con empleo asalariado positivo solo en T1. De ellas, 880 declararon haber operado los doce meses. El análisis conserva estos valores tal como los publicó el INEI y comprueba la sensibilidad restringiendo el ejercicio a las 8.929 empresas con asalariados en cada uno de los cuatro trimestres. El exceso principal de 17–20 es entonces 54,9%; las brechas de crecimiento son +0,62 puntos frente a 16–18 y +1,31 frente a 20–22. Una firma puede operar sin asalariados. Los datos por sí solos no permiten clasificar todos los ceros como cese o como omisión.

## Comercio antes de la reforma

En el formulario F2 de comercio para 2009 aparecen 110 empresas con 19 asalariados y 87 con 20. Al excluir la división 45 (vehículos) según el directorio de empresas, quedan 100 y 79. Al seleccionar únicamente las divisiones 46 y 47 (mayorista y minorista), quedan 91 y 74. El formulario incluye 179 observaciones clasificadas fuera de las tres divisiones comerciales. Son frecuencias muestrales sin ponderar. En los archivos revisados no se identificó un factor de expansión. El SENATI también depende de cuántos trabajadores se dedicaban a tareas cubiertas durante el año anterior. Clasificar por actividad principal de la firma no permite verificar su exposición individual.

## Replicación

Descargue los ZIP completos del INEI para [2020](https://www.inei.gob.pe/media/DATOS_ABIERTOS/EEA/DATA/2020.zip) y [2010](https://www.inei.gob.pe/media/DATOS_ABIERTOS/EEA/DATA/2010.zip). Los siguientes comandos usan Python 3 y R base y se ejecutan en la carpeta de los scripts. Los extractos empresariales se generan en `datos/`; los resultados distribuidos son agregados.

```sh
python3 extract.py 2020.zip datos
python3 annual.py 2020.zip datos
Rscript densidad.R datos/firm_quarters.csv datos/annual_firms.csv resultados
Rscript crecimiento.R datos/firm_quarters.csv resultados
Rscript figura.R resultados
python3 trade2009.py 2010.zip resultados
```

`densidad.csv` y `celdas.csv` distinguen trimestres de partida, cuatro trimestres, cada trimestre por separado, medida anual y restricciones de cobertura. `crecimiento_19_superiores.csv` conserva números de firmas, intervalos, episodios y brechas. `multiplicidad_crecimiento_locadores.csv` compara las cuatro pruebas de referencia. Las auditorías de extracción anual y trimestral se generan en `datos/` y se incluyen con los resultados.

**Documentación.** [Ficha técnica EEA 2020](https://www.inei.gob.pe/media/DATOS_ABIERTOS/EEA/FICHA_TECNICA/2020/767-Ficha.pdf) · [Capítulo 11 de comercio, pp. 153–154](https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1874/libro.pdf) · [Formulario F2 de comercio 2009](https://proyectos.inei.gob.pe/iinei/srienaho/Descarga/DocumentosMetodologicos/2010-105/EEA_F2_Comercio.pdf) · [Ley 26272, arts. 11–13](https://leyes.congreso.gob.pe/Documentos/Leyes/26272.pdf).
