import pandas as pd
import streamlit as st

from db import engine

st.set_page_config(page_title="Log Anomali Tespiti", layout="wide")

st.title(" Log Anomali Tespiti")

st.caption("Tüm veriler PostgreSQL'den SQL sorgularıyla okunuyor.")


@st.cache_data
def sorgu(sql, params=None):
    return pd.read_sql(sql, engine, params=params)


# 1 Genel durum
ozet = sorgu("""
    SELECT COUNT(*) AS toplam,
           COUNT(*) FILTER (WHERE b.label = 'Anomaly')     AS gercek_anomali,
           COUNT(*) FILTER (WHERE p.predicted = 'Anomaly') AS tahmin_anomali
    FROM predictions p
    JOIN blocks b ON b.block_id = p.block_id
    WHERE p.run_id = (SELECT MAX(run_id) FROM predictions)
""").iloc[0]

c1, c2, c3 = st.columns(3)
c1.metric("Toplam blok", f"{ozet.toplam:,}")
c2.metric("Gerçek anomali", f"{ozet.gercek_anomali:,}")

c3.metric("Modelin bulduğu anomali", f"{ozet.tahmin_anomali:,}")

# 2 Model karşılaştırması (model_runs tablosundan)
st.subheader("Model karşılaştırması (test verisi)")
modeller = sorgu("""
    SELECT model_name AS model, accuracy_score AS accuracy, precision_score AS precision,
           recall_score AS recall, f1_score AS f1, train_seconds AS sure_sn
    FROM model_runs ORDER BY run_id
""")
st.dataframe(modeller.round(3), hide_index=True, width="stretch")
st.bar_chart(modeller.set_index("model")[["precision", "recall", "f1"]], stack=False)



# 3 En şüpheli bloklar
st.subheader("En şüpheli bloklar")
esik = st.slider("En düşük anomali olasılığı", 0.0, 1.0, 0.5, 0.05)
supheli = sorgu("""
    SELECT p.block_id, round(p.score::numeric, 3) AS olasilik, p.predicted AS tahmin, b.label AS gercek
    FROM predictions p
    JOIN blocks b ON b.block_id = p.block_id
    WHERE p.run_id = (SELECT MAX(run_id) FROM predictions) AND p.score >= %(esik)s
    ORDER BY p.score DESC
    LIMIT 100
""", {"esik": esik})
st.dataframe(supheli, hide_index=True, width="stretch")




# 4 Blok detayı: olay dizisi

st.subheader("Blok detayı")
secilen = st.selectbox("Blok seç", supheli["block_id"]) if len(supheli) else None
if secilen:
    olaylar = sorgu("""
        SELECT e.seq_no AS sira, e.event_id AS olay, t.template AS sablon
        FROM block_events e
        JOIN event_templates t ON t.event_id = e.event_id
        WHERE e.block_id = %(b)s
        ORDER BY e.seq_no
    """, {"b": secilen})
    st.write(f"**{secilen}** bloğunda {len(olaylar)} olay var.")

    st.dataframe(olaylar, hide_index=True, width="stretch")