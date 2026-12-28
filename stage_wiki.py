from pathlib import Path
import pandas as pd
input_path = Path('./data/raw/wiki.html')
output_path = Path('./data/staged/wiki.parquet')

data = pd.read_html(input_path,match='Location', encoding='utf-8')
if len(data) != 1:
    raise ValueError(f'There are {len(data)} table(s)')
init_length = len(data[0])
data_clean = data[0].copy()
mapping_dict = {
    'Team': 'team_name',
    'Location': 'location',
    'Stadium': 'stadium',
    'Capacity': 'capacity'
}
data_clean = data_clean.rename(columns=mapping_dict, errors='raise')
data_clean = data_clean.astype({'team_name':'string', 'location':'string', 'stadium':'string', 'capacity':'string'})
for col in data_clean.columns:
    if col != 'capacity':
        data_clean[col] = data_clean[col].str.strip()
    else:
        data_clean[col] = data_clean[col].str.replace(r'\[.*?\]','', regex=True).str.replace(',', '', regex=False).str.strip()
        data_clean[col] = pd.to_numeric(data_clean[col], errors='coerce').astype('Int64')
data_clean['source'] = 'wikipedia'
if len(data_clean) != init_length or (len(data_clean)!=20):
    raise ValueError('Length is incorrect')
if data_clean.duplicated(subset='team_name').any():
    raise ValueError('There shouldnt be any duplicates')
if (data_clean['capacity'] > 150000).any() or (data_clean['capacity'] < 5000).any():
    raise ValueError('In this column numbers must be between 5000 and 150000')
if (data_clean['team_name'].isna().any()) or (data_clean['location'].isna().any()) or (data_clean['stadium'].isna().any()) or (data_clean['capacity'].isna().any()):
    raise ValueError('These columns are not supposed to be empty')
output_path.parent.mkdir(parents=True, exist_ok=True)
data_clean.to_parquet(path=output_path, compression='zstd', index=False)
print(f'{len(data_clean)} rows have been cleaned and saved to {output_path}')
print(data_clean.head(20).sort_values(by='capacity', ascending=True))
