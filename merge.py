import pandas as pd

fbref_data = pd.read_parquet(path='./data/staged/fbref_pl_standard.parquet')
fpl_data = pd.read_parquet(path='./data/staged/fpl.parquet')
wiki_data = pd.read_parquet(path='./data/staged/wiki.parquet')
x = set(fbref_data['team_name'].unique())
y = set(fpl_data['team_name'].unique())
z = set(wiki_data['team_name'].unique())
print(z-y)
print(y-z)
print(z-x)
print(x-z)
