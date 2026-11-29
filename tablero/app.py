# =============================================================================
# Tablero · Logro satisfactorio en Matemática (ENLA 2024, 6.° de primaria)
# Mori Sánchez, M. P. y Arce Saavedra, B. J. · Ciencia de Datos e IA Aplicada (UPeU)
# Ejecutar en local:  streamlit run tablero/app.py
# =============================================================================
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve
from sklearn.model_selection import StratifiedGroupKFold

# ===== CONFIGURACIÓN (con otros datos, cambia solo estas líneas) =====
ARCHIVO = "data/enla6p_2024_modelado_mat.csv"     # CSV dentro de la carpeta del tablero
OBJETIVO = "logro_mat"                              # columna que se predice
POSITIVO = "Satisfactorio"                          # valor que se quiere detectar
GRUPO = "id_ie"                                     # institución educativa: separa entrenamiento y prueba
EXCLUIR = []                                        # otras columnas que no deben entrar
TITULO = "¿Predice el contexto escolar el logro satisfactorio en Matemática? ENLA 2024, 6.° de primaria"
FUENTE = ("Datos: base muestral ENLA 2024, 6.° de primaria (MINEDU-UMC), curada en "
          "github.com/mmoris-code/DATASET_ENLA_6_2024. Random Forest de 300 árboles, semilla 2026.")
SEMILLA, HOJA = 2026, 50
# =====================================================================

BASE = Path(__file__).parent
st.set_page_config(page_title="Tablero ENLA 2024", layout="wide")
st.title(TITULO)
st.caption(FUENTE)


@st.cache_resource(show_spinner="Entrenando el modelo (una sola vez)…")
def preparar():
    df = pd.read_csv(BASE / ARCHIVO)
    y = (df[OBJETIVO].astype(str) == POSITIVO).astype(int)
    grupos = df[GRUPO]
    crudo = df.drop(columns=[OBJETIVO, GRUPO] + EXCLUIR)
    X = pd.get_dummies(crudo, drop_first=True, dtype=float)
    i_tr, i_te = next(StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=SEMILLA).split(X, y, grupos))
    modelo = RandomForestClassifier(n_estimators=300, max_features="sqrt", min_samples_leaf=HOJA,
                                    random_state=SEMILLA, n_jobs=-1).fit(X.iloc[i_tr], y.iloc[i_tr])
    p_te = modelo.predict_proba(X.iloc[i_te])[:, 1]
    sub = X.iloc[i_te].sample(3000, random_state=SEMILLA)
    imp = permutation_importance(modelo, sub, y.loc[sub.index], scoring="roc_auc", n_repeats=5, random_state=SEMILLA)
    peso = pd.Series(imp.importances_mean, index=X.columns).sort_values(ascending=False)
    return df, crudo, X, y, i_tr, i_te, modelo, p_te, peso


df, crudo, X, y, i_tr, i_te, modelo, p_te, peso = preparar()
y_te = y.iloc[i_te].values
metricas = {}
ruta_m = BASE / "data" / "metricas.json"
if ruta_m.exists():
    metricas = json.loads(ruta_m.read_text(encoding="utf-8"))

t1, t2, t3, t4 = st.tabs(["Mi modelo", "Umbral y errores", "¿Qué variables pesan?", "Probar un caso"])

with t1:
    c1, c2, c3 = st.columns(3)
    c1.metric("Estudiantes", f"{len(df):,}".replace(",", " "), f"{y.mean():.1%} con logro satisfactorio", delta_color="off")
    if "rf_auc_vc" in metricas:
        m, s = metricas["rf_auc_vc"]
        c2.metric("AUC en validación cruzada (agrupada por IE)", f"{m:.3f} ± {s:.3f}")
    c3.metric("AUC en el examen final (IE no vistas)", f"{roc_auc_score(y_te, p_te):.3f}")
    st.markdown(
        "El AUC va de 0,5 (azar) a 1 (perfecto). Un valor cercano a 0,70 indica que el contexto escolar "
        "**ordena moderadamente** a los estudiantes según su probabilidad de logro, pero no basta para decidir "
        "sobre un estudiante concreto. El examen final usa instituciones educativas que el modelo no vio.")
    fpr, tpr, _ = roc_curve(y_te, p_te)
    fig = go.Figure([go.Scatter(x=fpr, y=tpr, mode="lines", name="Random Forest"),
                     go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(dash="dash", color="gray"), name="Azar")])
    fig.update_layout(height=380, xaxis_title="Falsas alarmas (1 − especificidad)", yaxis_title="Sensibilidad",
                      title="Curva ROC en el examen final")
    st.plotly_chart(fig, width="stretch")

with t2:
    u0 = float(metricas.get("umbral", float(y.iloc[i_tr].mean())))
    umbral = st.slider("Umbral: desde qué probabilidad el modelo dice «logro satisfactorio»", 0.05, 0.60, round(u0, 2), 0.01)
    vn, fp, fn, vp = confusion_matrix(y_te, (p_te >= umbral).astype(int), labels=[0, 1]).ravel()
    a, b, c = st.columns(3)
    a.metric("Sensibilidad", f"{vp / (vp + fn):.1%}", f"{vp} de {vp + fn} detectados", delta_color="off")
    b.metric("Especificidad", f"{vn / (vn + fp):.1%}", f"{fp} falsas alarmas", delta_color="off")
    c.metric("De cada 100 que el modelo marca, logran", f"{100 * vp / max(vp + fp, 1):.0f}")
    st.table(pd.DataFrame([[vp, fn], [fp, vn]], index=["Logró satisfactorio", "No logró"],
                          columns=["El modelo dice «logra»", "El modelo dice «no logra»"]))
    st.caption(f"Umbral sugerido por la validación cruzada (índice de Youden): {u0:.3f}. "
               "Ningún umbral elimina los dos errores a la vez.")

with t3:
    top = peso.head(12).sort_values()
    fig = go.Figure(go.Bar(x=top.values, y=top.index, orientation="h", marker_color="#1f4e79"))
    fig.update_layout(height=460, xaxis_title="Cuánto baja el AUC si se desordena la variable (permutación)",
                      title="Las variables en que más se apoya el modelo")
    st.plotly_chart(fig, width="stretch")
    st.info("Estas importancias describen en qué se apoya el modelo; no prueban que una variable cause el logro.")

with t4:
    st.write("Elige un estudiante del examen final y cambia sus datos para ver cómo cambia la probabilidad (contrafactual).")
    idx = st.number_input("N.° de caso del examen final", 0, len(i_te) - 1, 0)
    fila = crudo.iloc[i_te[int(idx)]].copy()
    cols = st.columns(3)
    nuevo = {}
    etiquetas = {"gestion": "Gestión de la IE", "area": "Área", "sexo": "Sexo", "dre": "DRE (región)",
                 "n_eval_ie": "Estudiantes evaluados en la IE", "n_eval_seccion": "Estudiantes evaluados en la sección"}
    for j, col in enumerate(crudo.columns):
        with cols[j % 3]:
            if not pd.api.types.is_numeric_dtype(crudo[col]):
                opciones = sorted(crudo[col].unique())
                nuevo[col] = st.selectbox(etiquetas.get(col, col), opciones, index=opciones.index(fila[col]))
            else:
                nuevo[col] = st.slider(etiquetas.get(col, col), int(crudo[col].min()), int(crudo[col].max()), int(fila[col]))
    caso = pd.get_dummies(pd.concat([crudo, pd.DataFrame([nuevo])], ignore_index=True), drop_first=True, dtype=float)
    caso = caso.reindex(columns=X.columns, fill_value=0.0).iloc[[-1]]
    p0 = modelo.predict_proba(X.iloc[[i_te[int(idx)]]])[0, 1]
    p1 = modelo.predict_proba(caso)[0, 1]
    real = "Satisfactorio" if y.iloc[i_te[int(idx)]] == 1 else "No satisfactorio"
    st.metric("Probabilidad de logro satisfactorio", f"{p1:.1%}", f"{p1 - p0:+.1%} respecto de sus datos reales")
    st.caption(f"Resultado real de este estudiante: {real}. Probabilidad con sus datos reales: {p0:.1%}.")
