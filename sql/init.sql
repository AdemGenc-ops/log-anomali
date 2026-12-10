-- Veritabanı ilk kez oluşturulurken her biri sırayla çalışır (docker-compose)
\echo '1/6 Tablolar oluşturuluyor...'
\i /sql/schema.sql
\echo '2/6 Şablonlar ve bloklar yükleniyor...'
\i /sql/load.sql
\echo '3/6 Olaylar yükleniyor (birkaç dakika sürebilir)...'
\i /sql/load_events.sql
\echo '4/6 Özellik view''ı hesaplanıyor...'
\i /sql/features.sql
\echo '5/6 Model tabloları oluşturuluyor...'
\i /sql/model_runs.sql
\i /sql/predictions.sql
\echo '6/6 Veritabanı hazır.'