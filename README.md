# HDFS Loglarında Anomali Tespiti

Veritabanı ve Makine Öğrenmesi Entegrasyonu — Veritabanı ve Yönetimi dersi dönem projesi
  Hazırlayan: Adem Genç

**Demo videosu:** https://www.youtube.com/watch?v=sVbuyCzy4rI
**Medium yazısı:** https://medium.com/@240411014/11-milyon-log-sat%C4%B1r%C4%B1nda-anomali-av%C4%B1-postgresql-ile-makine-%C3%B6%C4%9Frenmesini-%C3%A7al%C4%B1%C5%9Ft%C4%B1rmak-6ca7309bcbc6

Hadoop Dağıtık Dosya Sistemi (HDFS) loglarını PostgreSQL veritabanında saklayan, model için gereken özellikleri **SQL ile** üreten, makine öğrenmesi modelleriyle anomali tespiti yapan ve sonuçları **tekrar veritabanına** yazan uçtan uca bir sistem.

## Sistemin çalışma akışı

![Sistem mimarisi ve veri akışı](docs/mimari.png)

Veri veritabanına girer (1,2), veritabanında SQL ile işlenir (3), model için SQL ile çekilir (4), modelin sonuçları tekrar veritabanına yazılır (5,6) ve arayüz bunları SQL ile okuyup kullanıcıya gösterir (7,8). Düzenlenebilir diyagram: [`docs/mimari_diyagram.drawio`](docs/mimari_diyagram.drawio)

## Veritabanı tasarımı (ER diyagramı)

![ER diyagramı](docs/er_diyagram.png)

Ham veriler üç tabloda tutulur: `event_templates` (29 olay şablonu), `blocks` (575.061 blok ve etiketi) ve `block_events` (11,2 milyon olay satırı; birincil anahtar `(block_id, seq_no)`). Model çıktıları `model_runs` (her eğitimin metrikleri, parametreler JSONB) ve `predictions` (her blok için tahmin) tablolarına yazılır. Model girdisi olan olay sayım matrisi `block_features` materialized view'ı ile SQL'de hesaplanır.

| Bileşen | Teknoloji |
|---|---|
| Veritabanı | PostgreSQL 17 (Docker) |
| Veri işleme | Python 3, pandas, SQLAlchemy, psycopg |
| Modeller | scikit-learn: Random Forest (denetimli), Isolation Forest (denetimsiz) |
| Arayüz | Streamlit |
| Kurulum | Docker Compose |

## Veri seti

[Loghub](https://github.com/logpai/loghub) HDFS_v1 veri seti: 11.175.629 log satırı, 575.061 blok (16.838 anomali, %2,9). Dosyalar resmi Zenodo kaydından indirilir:

https://zenodo.org/records/8196385/files/HDFS_v1.zip?download=1

## Kurulum (Docker Compose ile)

**Gereksinim:** Docker Desktop

1. Projeyi indirin ve klasöre girin.
2. Veri setini indirip zip'i `data/HDFS_v1/` klasörüne açın. Sonuçta şu dosyalar bulunmalıdır:
   ```
   data/HDFS_v1/preprocessed/anomaly_label.csv
   data/HDFS_v1/preprocessed/Event_traces.csv
   data/HDFS_v1/preprocessed/HDFS.log_templates.csv
   ```
3. Veritabanını başlatın. İlk açılışta tablolar otomatik oluşturulur ve veriler yüklenir (3–8 dakika):
   ```
   docker compose up -d db
   docker compose logs -f db
   ```
   `6/6 Veritabanı hazır.` ve ardından `database system is ready to accept connections` satırı görününce `Ctrl+C` ile izlemeyi bırakın.
4. Modelleri eğitin ve tahminleri veritabanına yazın:
   ```
   docker compose run --rm app python train.py
   docker compose run --rm app python predict.py
   ```
5. Arayüzü başlatın ve tarayıcıda **http://localhost:8501** adresini açın:
   ```
   docker compose up -d app
   ```
   
6. (İsteğe bağlı) Veritabanını tarayıcıdan incelemek için pgAdmin'i başlatın ve **http://localhost:5050** adresini açın:
7. docker compose up -d pgadmin

- Giriş: `admin@loganomali.com` / `vtys123`
- Sunucu ekleyin: Host `db`, Port `5432`, Kullanıcı `postgres`, Şifre `vtys123`


## Yerel geliştirme (Docker olmadan Python)

```
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell
pip install -r requirements.txt
copy .env.example .env
python train.py
python predict.py
streamlit run app.py
```

Veritabanı yine `docker compose up -d db` ile çalıştırılır.

## Proje yapısı

```
├── docs/
│   ├── mimari.png          # mimari diyagram (görsel)
│   ├── mimari_diyagram.drawio
│   ├── er_diyagram.png     # ER diyagramı (görsel)
│   └── er_diyagram.drawio
├── sql/
│   ├── init.sql            # kurulum sırası (Docker ilk açılışta çalıştırır)
│   ├── schema.sql          # tablolar: event_templates, blocks, block_events
│   ├── load.sql            # şablonların ve blokların yüklenmesi (COPY)
│   ├── load_events.sql     # olay listelerinin satırlara bölünmesi (ETL)
│   ├── features.sql        # block_features: olay sayım matrisi (materialized view)
│   ├── model_runs.sql      # eğitim sonuçları tablosu
│   ├── predictions.sql     # tahminler tablosu
│   ├── json_tablosu.sql    # deney için JSONB tablosu
│   ├── check_load.sql      # yükleme doğrulama sorguları
│   └── rapor_sorgulari.sql # SQL ile confusion matrix
├── db.py                   # veritabanı bağlantısı
├── train.py                # model eğitimi ve test, sonuçlar model_runs'a
├── predict.py              # tahminler predictions tablosuna
├── deney.py                # veri yapısı ve indeks deneyi
├── app.py                  # Streamlit arayüzü
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Sonuçlar (test verisi, 115.013 blok)

| Model | Accuracy | Precision | Recall | F1 | Eğitim süresi |
|---|---|---|---|---|---|
| Random Forest | 0,9999 | 0,997 | 0,999 | 0,998 | 7,7 sn |
| Isolation Forest | 0,983 | 0,761 | 0,615 | 0,680 | 2,1 sn |

**Veri yapısı deneyi:**

| Yöntem | Okuma süresi | Disk |
|---|---|---|
| Materialized view (ilişkisel sütunlar) | 4,1 sn | 191 MB |
| Her seferinde canlı hesaplama | 10,3 sn | – |
| JSONB doküman | 11,1 sn | 371 MB |

`event_id` sütununa indeks eklemek, ilgili sorguyu 0,295 sn'den 0,012 sn'ye indirmiştir (yaklaşık 25 kat).

## Sorun giderme

- **Port 5432 kullanımda:** Bilgisayarda başka bir PostgreSQL çalışıyor olabilir. Durdurun veya `docker-compose.yml` dosyasında `"5432:5432"` yerine örneğin `"5434:5432"` yazın.
- **Tablolar oluşmadı (`relation ... does not exist`):** Kurulum betiği yarıda kesildiyse PostgreSQL sonraki açılışlarda kurulumu atlar. Temiz kurulum için: `docker compose down -v` ardından 3. adımdan itibaren tekrar edin.

## Kaynaklar

1. W. Xu, L. Huang, A. Fox, D. Patterson, M. Jordan, "Detecting Large-Scale System Problems by Mining Console Logs," *Proc. 22nd ACM Symposium on Operating Systems Principles (SOSP)*, 2009.
2. J. Zhu, S. He, P. He, J. Liu, M. R. Lyu, "Loghub: A Large Collection of System Log Datasets for AI-driven Log Analytics," *IEEE International Symposium on Software Reliability Engineering (ISSRE)*, 2023.
