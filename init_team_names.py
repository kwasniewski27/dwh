import pandas as pd
from pathlib import Path
input_path_fpl = Path('./data/staged/fpl.parquet')
input_path_wiki = Path('./data/staged/wiki.parquet')
input_path_fbref = Path('./data/staged/fbref_pl_standard.parquet')
output_path_wiki = Path('./data/final/dim_teams.parquet')
output_path_fpl = Path('./data/final/fpl.parquet')
output_path_fbref = Path('./data/final/fbref.parquet')

data_fpl = pd.read_parquet(path=input_path_fpl)
data_wiki = pd.read_parquet(path=input_path_wiki)
data_fbref = pd.read_parquet(path=input_path_fbref)
mapping = {
    'Arsenal': 'ARS',
    'Aston Villa': 'AVL',
    'Bournemouth': 'BOU',
    'Brentford': 'BRE',
    'Brighton & Hove Albion': 'BHA',
    'Chelsea': 'CHE',
    'Coventry City': 'COV',
    'Crystal Palace': 'CRY',
    'Everton': 'EVE',
    'Fulham': 'FUL',
    'Hull City': 'HUL',
    'Ipswich Town': 'IPS',
    'Leeds United': 'LEE',
    'Liverpool': 'LIV',
    'Manchester City': 'MCI',
    'Manchester United': 'MUN',
    'Newcastle United': 'NEW',
    'Nottingham Forest': 'NFO',
    'Sunderland': 'SUN',
    'Tottenham Hotspur': 'TOT'
}

fpl_exceptions = {
    'Brighton': 'Brighton & Hove Albion',
    'Leeds': 'Leeds United',
    'Man City': 'Manchester City',
    'Man Utd': 'Manchester United',
    'Newcastle': 'Newcastle United',
    "Nott'm Forest": 'Nottingham Forest',
    'Spurs': 'Tottenham Hotspur'
}

fbref_exceptions = {
    'Brighton': 'Brighton & Hove Albion',
    'Manchester Utd': 'Manchester United',
    'Newcastle': 'Newcastle United',
    'Nottingham': 'Nottingham Forest',
    'Tottenham': 'Tottenham Hotspur'
}

data_wiki['team_id'] = data_wiki['team_name'].map(mapping).astype('string')
data_fpl['team_name'] = data_fpl['team_name'].replace(fpl_exceptions)
data_fpl['team_id'] = data_fpl['team_name'].map(mapping).astype('string')
data_fbref['team_name'] = data_fbref['team_name'].replace(fbref_exceptions)
data_fbref['team_id'] = data_fbref['team_name'].map(mapping).astype('string')
data_wiki = data_wiki[['team_id', 'team_name', 'location', 'stadium', 'capacity', 'source']]
if len(data_wiki) != 20:
    raise ValueError('Wrong number of rows')
if (data_wiki.duplicated(subset='team_name').any()) or (data_wiki.duplicated(subset='team_id').any()):
    raise ValueError('There are duplicates')
if (data_wiki['team_id'].isna().any()) or (data_fpl['team_id'].isna().any()) or (data_fbref['team_id'].isna().any()):
    raise ValueError('There should be no empty values')
output_path_wiki.parent.mkdir(parents=True, exist_ok=True)
data_wiki.to_parquet(path=output_path_wiki, compression='zstd', index=False)
data_fpl.to_parquet(path=output_path_fpl, compression='zstd', index=False)
data_fbref.to_parquet(path=output_path_fbref, compression='zstd', index=False)
print(f'{len(data_wiki)} rows have been saved to {output_path_wiki},\n {len(data_fpl)} rows have been saved to {output_path_fpl}, \n {len(data_fbref)} rows have been saved to {output_path_fbref}')