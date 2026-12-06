# Determinantes socioeducativos del rendimiento en lectura y matemática (ENLA 2024, 6.° primaria)

**Autores:** María del Pilar Mori Sánchez y Boris Jesús Arce Saavedra
**Institución:** Escuela de Posgrado, Universidad Peruana Unión (UPeU). Segunda Especialidad en Ciencia de Datos e IA Aplicada
**Versión:** `v1.0.0` (Unidad III; la Unidad I quedó en `v1.0-unidad1`)  
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24662458.svg)](https://doi.org/10.5281/zenodo.24662458)  
**DOI de la versión final v2.0.0 (Zenodo):** se asigna al publicar la versión; queda registrado en el artículo y en esta línea.  
**DOI de la versión v1.0.0 (avance Unidad III):** https://doi.org/10.5281/zenodo.24662458  
**DOI de todas las versiones:** https://doi.org/10.5281/zenodo.24662457  
**Tablero interactivo:** https://enla2024-matematica.streamlit.app

## Pregunta de investigación
¿De qué manera el área geográfica, la gestión de la institución educativa y el sexo del estudiante se asocian con la medida y el nivel de logro en lectura y matemática de los estudiantes de 6.° grado de primaria evaluados en la ENLA 2024?

## Datos
- **Fuente:** Ministerio de Educación del Perú, Oficina de Medición de la Calidad de los Aprendizajes (UMC). Evaluación Nacional de Logros de Aprendizaje (ENLA) 2024, 6.° grado de primaria, base muestral.
- **Archivo crudo:** `data/raw/BD_6P ENLA muestral 2024.xlsx` (105 242 estudiantes, 21 variables). No se modifica.
- **Dataset curado:** `data/processed/enla6p_2024_curado.rds` y `.csv` (105 242 filas, 33 variables).
- **Términos de uso:** base de acceso público de la UMC; verificar las condiciones vigentes en el portal antes de redistribuir.

## Estructura
```
data/raw/            datos crudos (solo lectura)
data/processed/      dataset curado listo para modelar
R/00_dependencias.R  instalación de paquetes y actualización de renv.lock
R/01_preparacion.R   crudo -> curado, diccionario y registro de decisiones
analysis/            reporte Quarto (U1_producto.qmd) y su HTML renderizado
docs/                diccionario de datos, registro de decisiones y bitácora
notebooks/           cuadernos de Colab (Unidad II: S3S4_parte2, S56_red_con_mis_datos; Unidad III: Taller_Avance_Unidad_III_con_mis_datos, Auditoria_equidad_ENLA)
articulo/            versión final del artículo (PDF)
resultados/          figuras y métricas de la Unidad III (SHAP, ROC, tabla de modelos)
tablero/             tablero Streamlit (app.py, requirements.txt, data/)
requirements.txt     versiones de Python usadas en las Unidades II y III
CITATION.cff, LICENSE  cómo citar (Zenodo lo lee) y licencia MIT del código
```

## Unidad II: modelos predictivos
- `R/02_dataset_modelado.R` genera `data/processed/enla6p_2024_modelado_mat.csv` (103 522 estudiantes; respuesta `logro_mat`).
- `notebooks/S3S4_parte2.ipynb`: comparación automática de Elastic Net, Random Forest, XGBoost y LightGBM (paso B6).
- `notebooks/S56_red_con_mis_datos.ipynb`: redes neuronales frente a Elastic Net y Random Forest (tarea 4, sesiones 5 y 6).

## Cómo reproducir
1. Clone el repositorio y abra `DATASET_ENLA_6_2024.Rproj` en RStudio.
2. En la consola: `renv::restore()`. Si `renv.lock` aún no incluye los paquetes, ejecute `source("R/00_dependencias.R")`.
3. Prepare los datos: `source("R/01_preparacion.R")`.
4. Renderice el reporte desde la pestaña Terminal de RStudio: `quarto render analysis/U1_producto.qmd`.

## Uso de IA generativa
- **Herramienta:** Claude (Anthropic).
- **Etapa:** preparación de datos, ingeniería de características y redacción del reporte.
- **Para qué:** estructurar el script de preparación, el diccionario y el registro de decisiones, y redactar una versión preliminar del reporte.
- **Verificación:** todas las cifras se calculan por código; los autores revisaron el código y contrastaron conteos, faltantes y medias con la base cruda.


## Unidad III: interpretación y reproducibilidad
- `notebooks/Taller_Avance_Unidad_III_con_mis_datos.ipynb`: Random Forest con partición y validación cruzada **agrupadas por institución educativa**, umbral elegido por validación cruzada (Youden), SHAP global, un caso explicado con SHAP y LIME, y contrafactual. Semilla 2026.
- `notebooks/comparar_modelos_agrupado.py`: Elastic Net, Random Forest, XGBoost y LightGBM con la misma partición agrupada (Tabla 1 del artículo).
- `analysis/informe_unidad3.qmd` → `informe_unidad3.html`: informe de Quarto generado con las salidas anteriores.
- `notebooks/Auditoria_equidad_ENLA.ipynb`: auditoría de equidad (laboratorio 4, A6 y A7): matriz de confusión por sexo, área, gestión y región, regla de cuatro quintos, modelo sin la variable sexo y umbral por sexo con su costo. Resultados en `resultados/auditoria_equidad.json` y `resultados/tabla_equidad_*.csv` (Tabla 3 y Anexo C del artículo).
- `articulo/Articulo_final_Mori_Arce.pdf`: versión final del artículo (producto académico integrador).
- `tablero/`: tablero interactivo (Mi modelo, Umbral y errores, ¿Qué variables pesan?, Probar un caso). En local: `streamlit run tablero/app.py`.

### Cómo reproducir (Python)
1. `pip install -r requirements.txt`
2. Ejecutar el cuaderno del taller (Colab: botón «Abrir en Colab» del propio cuaderno) y `python notebooks/comparar_modelos_agrupado.py`.
3. `quarto render analysis/informe_unidad3.qmd`

## Cómo citar
Mori Sánchez, M. P., & Arce Saavedra, B. J. (2026). *Determinantes socioeducativos del logro en Matemática: ENLA 2024, 6.° de primaria (datos curados, código e informes)* (v1.0.0) [Software y datos]. Zenodo. https://doi.org/10.5281/zenodo.24662458
