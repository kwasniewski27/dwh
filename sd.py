import soccerdata as sd

fbref = sd.FBref('ENG-Premier League', '2627')
standard_stats = fbref.read_player_season_stats(stat_type = 'standard')
new_columns = []
standard_stats_reset = standard_stats.reset_index()
for col in standard_stats_reset.columns:
    if col[1] != '':
        new_columns.append(col[0] + '_' + col[1])
    else:
        new_columns.append(col[0])
standard_stats_reset.columns = new_columns

standard_stats_reset.to_parquet('./data/raw/premier_league.parquet', engine = 'pyarrow', index = False, compression = 'zstd')
