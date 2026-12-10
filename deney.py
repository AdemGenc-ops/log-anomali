import time

import pandas as pd
from sqlalchemy import text

from db import engine

KOLONLAR = [f"e{i}" for i in range(1, 30)]


def olc(is_fonksiyonu, tekrar=3):
    """Aynı işi 3 kez yapar, en hızlı süreyi saniye olarak döndürür."""

    sureler = []
    for _ in range(tekrar):
        baslangic = time.perf_counter()
        is_fonksiyonu()
        sureler.append(time.perf_counter() - baslangic)
    return min(sureler)


def sql_calistir(sql):
    with engine.begin() as conn:
        conn.execute(text(sql))


# Deney 1:  Aynı özellikleri üç farklı yapıdan okumak

def a_materialized_view():
    return pd.read_sql("SELECT * FROM block_features", engine)


def b_canli_hesaplama():
    sayaclar = ", ".join(f"COUNT(*) FILTER (WHERE e.event_id = 'E{i}') AS e{i}" for i in range(1, 30))
    return pd.read_sql(f"""
        SELECT b.block_id, b.label, {sayaclar}
        FROM blocks b JOIN block_events e ON e.block_id = b.block_id
        GROUP BY b.block_id, b.label""", engine)


def c_jsonb():
    df = pd.read_sql("SELECT block_id, label, features FROM block_features_json", engine)
    return pd.DataFrame(df["features"].tolist())[KOLONLAR]   # JSON -> sütunlar


sonuclar = []
for ad, fonksiyon in [("Materialized view (ilişkisel sütunlar)", a_materialized_view),
                      ("Her seferinde canlı hesaplama (11M satır)", b_canli_hesaplama),
                      ("JSONB doküman", c_jsonb)]:
    sure = olc(fonksiyon)

    sonuclar.append({"deney": "Özellik okuma", "yontem": ad, "sure_sn": round(sure, 3)})

    print(f"{ad:45s} {sure:8.3f} sn")

# Disk boyutu karşılaştırması
with engine.connect() as conn:
    for tablo in ["block_features", "block_features_json"]:
        boyut = conn.execute(text(f"SELECT pg_size_pretty(pg_total_relation_size('{tablo}'))")).scalar()
        print(f"{tablo:25s} disk boyutu: {boyut}")



# Deney 2: İndeksin etkisi

sorgu = "SELECT COUNT(DISTINCT block_id) FROM block_events WHERE event_id = 'E7'"

sql_calistir("DROP INDEX IF EXISTS idx_block_events_event_id")

sure_indekssiz = olc(lambda: pd.read_sql(sorgu, engine))

sql_calistir("CREATE INDEX idx_block_events_event_id ON block_events (event_id)")

sql_calistir("ANALYZE block_events")

sure_indeksli = olc(lambda: pd.read_sql(sorgu, engine))

print(f"\nE7 içeren blokları bulma - indekssiz: {sure_indekssiz:.3f} sn")
print(f"E7 içeren blokları bulma - indeksli : {sure_indeksli:.3f} sn")
sonuclar.append({"deney": "İndeks", "yontem": "event_id indekssiz", "sure_sn": round(sure_indekssiz, 3)})
sonuclar.append({"deney": "İndeks", "yontem": "event_id indeksli", "sure_sn": round(sure_indeksli, 3)})

# Sonuçları da veritabanına kaydet
pd.DataFrame(sonuclar).to_sql("deney_sonuclari", engine, if_exists="replace", index=False)
print("\nSonuçlar deney_sonuclari tablosuna yazıldı.")