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

endpoint = "https://api.aredl.net/v2/api/aredl/levels"
gdpc = {"User-Agent":"GD Percentile Calculator"}
aredl_response = urllib.request.urlopen(urllib.request.Request(endpoint,headers=gdpc))
aredl_all = pd.read_json(aredl_response)
aredl150 = aredl_all[:150]



# filtered for only what i care about
aredl_filtered = aredl150.copy()[["name","position","level_id"]]

aredl_filtered["victors"] = None

# for each level:
for index, row in aredl_filtered.iterrows():
  # set up victor list for this level
  victors_of_this_level = set()

  # verifier not included because aredl makes it unreasonably hard to add them
  # and they don't even count that record properly
  
  # aredl pages records in groups of 50
  # (maybe 100 but i'm sticking with 50 to be safe);
  # iterate until an empty list is returned
  not_done_yet =  True
  iter = 1  # aredl is 1-indexed
  while not_done_yet:
    time.sleep(0.2)
    level_id = row["level_id"]
    endpoint = f"https://api.aredl.net/v2/api/aredl/levels/{level_id}/records?page={iter}&per_page=50"
    gdpc = {"User-Agent":"GD Percentile Calculator"}
    aredl_demondata_response = urllib.request.urlopen(urllib.request.Request(endpoint,headers=gdpc))
    aredl_demondata_json = pd.read_json(aredl_demondata_response)
    aredl_demondata_df = pd.DataFrame(list(aredl_demondata_json['data']))

    # skip the loop when the list of victors is empty
    if aredl_demondata_df.empty:
      aredl_filtered.at[index, "victors"] = victors_of_this_level
      not_done_yet = False
      continue

    # convert victor from dict to username's string
    aredl_demondata_df["submitted_by"] = aredl_demondata_df["submitted_by"].str['global_name']

    # aredl only allows records of 100% so this part is easier :)
    for inner_index, record in aredl_demondata_df.iterrows():
      victors_of_this_level.add(record["submitted_by"])
    
    iter += 1
  
  # add victors of this level to the main table
  aredl_filtered.at[index,"victors"] = victors_of_this_level

  # track progress and be polite
  print(aredl_filtered.at[index, "name"] , aredl_filtered.at[index , "victors"])
  
  
# write victors to tab-separated values
victor_file = aredl_filtered[["name","victors"]]
with open("aredl_victors.tsv", "w", encoding="UTF-16") as file:
    for index, row in aredl_filtered.iterrows():
        file.write ( f"{victor_file.at[index, "name"]}\t{'\t'.join(victor_file.at[index, "victors"])}\n" )
