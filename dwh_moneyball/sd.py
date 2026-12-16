import soccerdata as sd

fbref = sd.FBref('ENG-Premier League', '2627')
player_season_stats = fbref.read_player_season_stats(stat_type = 'standard')
