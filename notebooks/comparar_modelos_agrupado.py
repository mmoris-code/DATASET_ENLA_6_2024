# Tabla 1 del artículo: cuatro modelos con la misma partición agrupada por IE (semilla 2026)
import json, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.model_selection import StratifiedGroupKFold, cross_validate
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, average_precision_score
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
SEMILLA = 2026
df = pd.read_csv("data/processed/enla6p_2024_modelado_mat.csv")
y = (df["logro_mat"] == "Satisfactorio").astype(int); g = df["id_ie"]
X = pd.get_dummies(df.drop(columns=["logro_mat", "id_ie"]), drop_first=True, dtype=float)
i_tr, i_te = next(StratifiedGroupKFold(4, shuffle=True, random_state=SEMILLA).split(X, y, g))
Xtr, Xte, ytr, yte, gtr = X.iloc[i_tr], X.iloc[i_te], y.iloc[i_tr], y.iloc[i_te], g.iloc[i_tr]
vc = StratifiedGroupKFold(5, shuffle=True, random_state=SEMILLA)
modelos = {
  "Elastic Net": make_pipeline(StandardScaler(), LogisticRegression(penalty="elasticnet", solver="saga", l1_ratio=0.5, C=0.5, max_iter=5000)),
  "Random Forest": RandomForestClassifier(n_estimators=300, max_features="sqrt", min_samples_leaf=50, random_state=SEMILLA, n_jobs=-1),
  "XGBoost": XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05, random_state=SEMILLA, n_jobs=2),
  "LightGBM": LGBMClassifier(n_estimators=300, learning_rate=0.05, random_state=SEMILLA, verbose=-1, n_jobs=2)}
out = {}
for n, m in modelos.items():
    r = cross_validate(m, Xtr, ytr, groups=gtr, cv=vc, scoring=["roc_auc", "average_precision"])
    m.fit(Xtr, ytr); p = m.predict_proba(Xte)[:, 1]
    out[n] = dict(auc_vc=[r["test_roc_auc"].mean(), r["test_roc_auc"].std()],
                  aucpr_vc=[r["test_average_precision"].mean(), r["test_average_precision"].std()],
                  auc_test=roc_auc_score(yte, p), aucpr_test=average_precision_score(yte, p))
    print(n, {k: np.round(v, 4) for k, v in out[n].items()}, flush=True)
json.dump(out, open("resultados/tabla1_modelos_agrupado.json", "w"), indent=1, default=float)
