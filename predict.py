import joblib
import pandas as pd
from sqlalchemy import text

from db import engine

MODEL_ADI = "RandomForest"   # en iyi sonucu veren model

# 1 Bu modelin en son eğitiminin run_id'sini bulan kod bloğu
with engine.connect() as conn:
    run_id = conn.execute(text(
        "SELECT MAX(run_id) FROM model_runs WHERE model_name = :ad"), {"ad": MODEL_ADI}).scalar()
print("Kullanılan run_id:", run_id)




# 2 Modeli ve veriyi yükleme kısmı
model = joblib.load(f"models/{MODEL_ADI}.joblib")
df = pd.read_sql("SELECT * FROM block_features", engine)

X = df[[f"e{i}" for i in range(1, 30)]]




# 3 Her blok için tahmin ve anomali skoru
df["score"] = model.predict_proba(X)[:, 1]                  # anomali olma olasılığı (0-1)
df["predicted"] = ["Anomaly" if t == 1 else "Normal" for t in model.predict(X)]

df["run_id"] = run_id




# 4 Sonuçları predictions tablosuna yazmaktadır
with engine.begin() as conn:
    conn.execute(text("DELETE FROM predictions WHERE run_id = :r"), {"r": run_id})
df[["block_id", "run_id", "score", "predicted"]].to_sql(
    "predictions", engine, if_exists="append", index=False, chunksize=10000, method="multi")


print("predictions tablosuna yazılan satır:", len(df))

print(df["predicted"].value_counts())