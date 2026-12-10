import pandas as pd
from db import engine

df = pd.read_sql("SELECT block_id, label, e3, e5, e11 FROM block_features LIMIT 5", engine)
print(df)