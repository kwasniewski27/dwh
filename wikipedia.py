import requests
from pathlib import Path

url = 'https://en.wikipedia.org/wiki/2026%E2%80%9327_Premier_League'
output_path = Path('./data/raw/wiki.html')

custom_settings = {
    'User-Agent': 'MyResearchBot/1.0 (https://github.com/kwasniewski27/dwh.git)'
}
response = requests.get(url=url, headers=custom_settings, timeout=15)
response.raise_for_status()
if 'text/html' not in response.headers.get('Content-Type',''):
    raise ValueError('text/html should appear in headers')
if 'wikitable' not in response.text:
    raise ValueError('wikitable should appear in scraped data')
output_path.parent.mkdir(parents=True, exist_ok=True)
with open(file=output_path, mode='w', encoding='utf-8') as file:
    file.write(response.text)
print(f'Everything went good, there are {len(response.text)} characters and the file has been saved to {output_path}')