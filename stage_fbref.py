from pathlib import Path
import pandas as pd

input_path = Path('./data/raw/premier_league.parquet')
output_path = Path('./data/staged/fbref_pl_standard.parquet')
output_path.parent.mkdir(parents=True, exist_ok=True)

data = pd.read_parquet(input_path)
if data.empty:
    raise ValueError('Something went wrong, there is no data')
raw_row_count = len(data)
print(raw_row_count)
rename_map = {
    'league': 'league',
    'season': 'season',
    'team': 'team_name',
    'player': 'player',
    'nation': 'nationality',
    'pos': 'position',
    'born': 'born_year',
    'Playing Time_MP': 'matches_played',
    'Playing Time_Starts': 'in_starting_eleven',
    'Playing Time_Min': 'playing_time',
    'Playing Time_90s': 'full_90m',
    'Performance_Gls': 'goals',
    'Performance_Ast': 'assists',
    'Performance_G+A': 'goals_plus_assists',
    'Performance_G-PK': 'non_penalty_goals',
    'Performance_PK': 'penalty_goals',
    'Performance_PKatt': 'penalty_attempted',
    'Performance_CrdY': 'yellow_cards',
    'Performance_CrdR': 'red_cards',    
}
drop_cols = {
   'age', 'Per 90 Minutes_Gls', 'Per 90 Minutes_Ast', 'Per 90 Minutes_G+A', 'Per 90 Minutes_G-PK', 'Per 90 Minutes_G+A-PK'
}
overlap = sorted(drop_cols & set(rename_map.keys()))
if  overlap:
    raise ValueError(f'There are common items in both sets: {overlap}')
col_key = rename_map.keys() | drop_cols
act_cols = set(data.columns)
missing_cols = sorted(col_key - act_cols)
unexpected_cols = sorted(act_cols - col_key)
if  missing_cols or unexpected_cols:
    raise ValueError(f'Missing: {missing_cols} \n Unexpected: {unexpected_cols}')
data = data.drop(columns=sorted(drop_cols))
data = data.rename(columns= rename_map, errors= 'raise')
print(len(data.columns), list(data.columns))

text = ['league', 'season', 'team_name', 'player', 'nationality', 'position']
integers = ['born_year', 'matches_played', 'in_starting_eleven', 'playing_time', 'goals', 'assists', 'goals_plus_assists', 'non_penalty_goals', 'penalty_goals', 'penalty_attempted', 'yellow_cards', 'red_cards']
fl = ['full_90m']
data[text] = data[text].astype('string')
data[integers] = data[integers].astype('Int64')
data[fl] = data[fl].astype('Float64')

for col in text:
    data[col] = data[col].str.replace(r'\s+', ' ', regex=True).str.strip()
for col in ('player', 'team_name'):
    data[col] = data[col].str.normalize('NFC')
position_split = data['position'].str.split(',', n=1, expand=True)
data['main_position'] = position_split[0].astype('string').str.strip().str.upper().replace('', pd.NA)
if len(position_split.columns) > 1:
    data['alternative_position'] = position_split[1].astype('string').str.strip().str.upper().replace('', pd.NA)
else:
    data['alternative_position'] = pd.Series(pd.NA, index= data.index, dtype = 'string')

if len(data) != raw_row_count:
    raise ValueError('The number of rows is inaccurate')
if data.duplicated(subset=['season', 'player', 'team_name']).any():
    raise ValueError('There are duplicates in this data')

data['source'] = 'fbref'
data.to_parquet(path=output_path, compression='zstd', index=False)
print(f'{len(data)} rows have been cleaned and saved to new file')