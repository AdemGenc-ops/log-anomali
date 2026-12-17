import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()                                  # .env dosyasını oku
engine = create_engine(os.environ["DB_URL"])   # veritabanı bağlantısını hazırlama kısmı