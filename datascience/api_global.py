import numpy as np
import pandas as pd
import urllib.request
import time


# get level list
# sort by ascending ratedplus rank
# extract top 150
# extract unique victors of each level
    # going in order so that only new victors are counted
    # also ensure that only 100% completions are counted

endpoint = "https://api.demonlist.org/level/classic/list?limit=150"
gdpc = {"User-Agent":"GD Percentile Calculator"}
global_response = urllib.request.urlopen(urllib.request.Request(endpoint,headers=gdpc))
global150 = pd.read_json(global_response)

global_list = global150['data']['levels']

global_df = pd.DataFrame(global_list)

# hardcoding UNSC and TS2L
for index, row in global_df.iterrows():
  if row["ingame_id"] == 10887708:
    global_df.at[index,"name"] = "Unnerfed Sakupen Circles"
  if row["ingame_id"] == 132854166:
    global_df.at[index,"name"] = "Thinking Space II Legacy"

# filtered for only what i care about
global_filtered = global_df.copy()[["id", "placement", "name", "verifier"]]

# change verifier column from vict to only verifier name string
global_filtered["verifier"] = global_filtered["verifier"].str['username']


global_filtered["victors"] = None

# for each level:
for index, row in global_filtered.iterrows():
  # set up victor list for this level
  victors_of_this_level = set()
  victors_of_this_level.add(row["verifier"])
  
  # global pages records in groups of 50; iterate until an empty list is returned
  not_done_yet =  True
  iter = 0
  while not_done_yet:
    time.sleep(0.2)
    level_id = row["id"]
    endpoint = f"https://api.demonlist.org/level/classic/record/list?level_id={level_id}&offset={iter*50}"
    gdpc = {"User-Agent":"GD Percentile Calculator"}
    global_demondata_response = urllib.request.urlopen(urllib.request.Request(endpoint,headers=gdpc))
    global_demondata_json = pd.read_json(global_demondata_response)
    global_demondata_df = pd.DataFrame(global_demondata_json['data']['records'])

    # skip the loop when the list of victors is empty
    if global_demondata_df.empty:
      global_filtered.at[index, "victors"] = victors_of_this_level
      not_done_yet = False
      continue

    # convert victor from dict to username's string
    global_demondata_df["user"] = global_demondata_df["user"].str['username']

    # filter to only username and percentage
    global_records = global_demondata_df.copy()[["user","percent"]]

    # keep only records of 100%
    for inner_index, record in global_records.iterrows():
      if int(record["percent"]) == 100:
        victors_of_this_level.add(record["user"])
    
    iter += 1
  
  # add victors of this level to the main table
  global_filtered.at[index,"victors"] = victors_of_this_level

  # track progress and be polite
  print(global_filtered.at[index, "name"] , global_filtered.at[index , "victors"])
  
  
# write victors to tab-separated values
victor_file = global_filtered[["name","victors"]]
with open("victors_global.tsv", "w", encoding="UTF-16") as file:
    for index, row in global_filtered.iterrows():
        file.write ( f"{victor_file.at[index, "name"]}\t{'\t'.join(victor_file.at[index, "victors"])}\n" )
