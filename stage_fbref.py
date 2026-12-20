from pathlib import Path

input_path = Path('./data/raw/premier_league.parquet')
output_path = Path('./data/staged/fbref_pl_standard.parquet')
output_path.parent.mkdir(parents=True, exist_ok=True)
