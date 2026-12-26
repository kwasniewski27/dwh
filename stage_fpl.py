from pathlib import Path
import pandas as pd
import json

input_path = Path('./data/raw/fpl.json')
output_path = Path('./data/staged/fpl.parquet')
with open(file=input_path, mode='r', encoding='utf-8') as file:
    data = json.load(file)
val_keys = {'elements', 'teams', 'element_types'}
if val_keys - data.keys():
    raise ValueError('Some keys are missing')
new_data = pd.DataFrame(data['elements'])
init_length = len(new_data)
if new_data.empty:
    raise ValueError('DataFrame is empty')
needed_cols = ['id', 'first_name', 'second_name', 'form', 'points_per_game', 'selected_by_percent', 'now_cost', 'web_name', 'team', 'minutes', 'goals_scored', 'assists', 'clean_sheets', 'own_goals', 'yellow_cards', 'red_cards', 'bonus', 'element_type']
final_data = new_data[needed_cols].copy()
teams = pd.DataFrame(data['teams'])
teams_clean = ['id', 'name']
teams_rename = {
    'id': 'team',
    'name': 'team_name'
}
teams = teams[teams_clean]
new_teams = teams.rename(columns=teams_rename, errors='raise')
final_data = pd.merge(final_data, new_teams, how='left', on='team')

positions = pd.DataFrame(data['element_types'])
positions_clean = ['id', 'singular_name_short']
position_rename = {
    'id': 'element_type',
    'singular_name_short': 'position'
}
positions = positions[positions_clean]
new_positions = positions.rename(columns=position_rename, errors='raise')
final_data = pd.merge(final_data, new_positions, how='left', on='element_type')

final_data['price'] = final_data['now_cost']/10
fl = ['form', 'points_per_game', 'selected_by_percent', 'price']
text = ['first_name', 'second_name', 'web_name', 'team_name', 'position']
integer = ['id', 'minutes', 'goals_scored', 'assists', 'clean_sheets', 'own_goals', 'yellow_cards', 'red_cards', 'bonus']
drop = ['now_cost', 'team', 'element_type']
for col in fl:
    final_data[col] = pd.to_numeric(final_data[col], errors='coerce')
final_data[text] = final_data[text].astype('string')
for col in text:
    final_data[col] = final_data[col].str.strip()
    
final_data[fl] = final_data[fl].astype('Float64')
final_data[integer] = final_data[integer].astype('Int64')
final_data = final_data.drop(columns=sorted(drop))
rename_map = {
    'id': 'fpl_id'
}
final_data = final_data.rename(columns=rename_map, errors='raise')
final_data['source'] = 'fpl'
if final_data.duplicated(subset='fpl_id').any():
    raise ValueError('There are multiple players with the same id')
if len(final_data) != init_length:
    raise ValueError('Number of rows is incorrect')
check = ['price' , 'minutes', 'goals_scored', 'assists', 'clean_sheets', 'own_goals', 'yellow_cards', 'red_cards', 'bonus']
for col in check:
    if (final_data[col] < 0).any():
        raise ValueError(f'Number(s) should be non-negative. Error occured in {col} column')
if (final_data['selected_by_percent'] > 100.0).any() or (final_data['selected_by_percent'] < 0).any():
    raise ValueError('This number should be between 0.0 and 100.0')
if (final_data['position'].isna().any()) or (final_data['team_name'].isna().any()):
    raise ValueError('Empty value')
output_path.parent.mkdir(parents=True, exist_ok=True)
final_data.to_parquet(path=output_path, compression='zstd', index=False)
print(f'{len(final_data)} rows have been cleaned and saved to the new file')