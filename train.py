import json
import os
import time

import joblib
import pandas as pd
from sqlalchemy import text
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

from db import engine

# 1) Veriyi veritabanından çekme işlemi yapılıyor


df = pd.read_sql("SELECT * FROM block_features", engine)
print("Çekilen blok sayısı:", len(df))




# 2) Ön işleme kısmı burası

X = df[[f"e{i}" for i in range(1, 30)]]           
y = (df["label"] == "Anomaly").astype(int)          
print("Eksik değer sayısı:", X.isna().sum().sum())

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)





# 3) İki model
modeller = {
    "RandomForest": RandomForestClassifier(
        n_estimators=100, class_weight="balanced", n_jobs=-1, random_state=42),
    "IsolationForest": IsolationForest(
        n_estimators=100, contamination=0.03, random_state=42),
}

os.makedirs("models", exist_ok=True)

for ad, model in modeller.items():
    baslangic = time.perf_counter()
    if ad == "RandomForest":
        model.fit(X_train, y_train)                         # etiketlerle öğrenir random forest
        tahmin = model.predict(X_test)
    else:
        model.fit(X_train)                                  # etiket görmeden öğrenir ısolation forest
        tahmin = (model.predict(X_test) == -1).astype(int)  # -1 = anomali
    sure = time.perf_counter() - baslangic

    sonuc = {
        "acc": accuracy_score(y_test, tahmin),
        "prec": precision_score(y_test, tahmin, zero_division=0),
        "rec": recall_score(y_test, tahmin),
        "f1": f1_score(y_test, tahmin),
    }
    print(f"\n=== {ad} ===")
    print({k: round(v, 4) for k, v in sonuc.items()}, f"süre={sure:.1f} sn")
    print("Confusion matrix [[TN FP] [FN TP]]:\n", confusion_matrix(y_test, tahmin))





    # 4) Sonucu veritabanına yazdıran bölüm burası
    with engine.begin() as conn:
        run_id = conn.execute(text("""
            INSERT INTO model_runs (model_name, params, accuracy_score, precision_score,
                                    recall_score, f1_score, train_seconds, n_train, n_test)
            VALUES (:ad, CAST(:params AS JSONB), :acc, :prec, :rec, :f1, :sure, :ntr, :nte)
            RETURNING run_id
        """), {"ad": ad, "params": json.dumps(model.get_params(), default=str),
               "sure": sure, "ntr": len(X_train), "nte": len(X_test), **sonuc}).scalar()






    # 5) Modeli dosyaya kaydet (tahmin adımında kullanılacak burası )
    joblib.dump(model, f"models/{ad}.joblib")
    print("model_runs'a yazıldı, run_id =", run_id)