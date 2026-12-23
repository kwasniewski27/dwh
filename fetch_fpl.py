import requests
import json
from pathlib import Path
url = 'https://fantasy.premierleague.com/api/bootstrap-static/'
output_path = Path('./data/raw/fpl.json')
custom_settings = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36'
}
response = requests.get(url=url, headers=custom_settings, timeout=15)
response.raise_for_status()
data = response.json()
keys = {'elements', 'teams', 'element_types'}

check_keys = keys - data.keys()
if  check_keys:
    raise ValueError(f'There is some missing data: {check_keys}')
players = data['elements']
teams = data['teams']
output_path.parent.mkdir(parents=True, exist_ok=True)
with open(file=output_path, mode='w', encoding='utf-8') as file:
    json.dump(data, file, ensure_ascii=False, indent=2)
print(f'Number of players: {len(players)}')
print(f'Number of teams: {len(teams)}')
print(f'File has been saved to: {output_path}')