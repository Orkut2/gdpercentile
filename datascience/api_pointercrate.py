import numpy as np
import pandas as pd
import urllib.request
import time


# get level list
# sort by ascending pointercrate rank
# extract top 150
# extract unique victors of each level
    # going in order so that only new victors are counted
    # also ensure that only 100% completions are counted

pointercrate_response100 = urllib.request.urlopen(urllib.request.Request("https://pointercrate.com/api/v2/demons/listed/?limit=100",headers={"User-Agent":"GD Percentile Calculator"}))
pointercrate100 = pd.read_json(pointercrate_response100)
pointercrate_response150 = urllib.request.urlopen(urllib.request.Request("https://pointercrate.com/api/v2/demons/listed/?limit=50&after=100",headers={"User-Agent":"GD Percentile Calculator"}))
pointercrate150 = pd.read_json(pointercrate_response150)


# full dump of all info on the top 150 levels
pointercrate_dump = pd.concat([pointercrate100, pointercrate150],ignore_index=True)


# filtered for only what i care about
pointercrate_filtered = pointercrate_dump.copy()[["id", "rated_position", "name", "verifier"]]

# change verifier column from dictionary to only verifier name
pointercrate_filtered["verifier"] = pointercrate_filtered["verifier"].str["name"]

# drop all unrated levels
pointercrate_filtered = pointercrate_filtered.dropna(subset=["rated_position"])

# iterate: for every entry in pointercrate_filtered,
    # if its rated position is nan : skip
    # add the verifier's name as a victor
    # add all victors
pointercrate_filtered["victors"] = None

for index, row in pointercrate_filtered.iterrows():
    victors_of_this_level = set()
    victors_of_this_level.add(row["verifier"])
    pointercrate_response_demondata = urllib.request.urlopen(urllib.request.Request(f"https://pointercrate.com/api/v2/demons/{row['id']}/",headers={"User-Agent": "GD Percentile Calculator"}))
    pointercrate_demondata = pd.read_json(pointercrate_response_demondata)
    pointercrate_victors = pointercrate_demondata["data"]["records"]
    for record in pointercrate_victors:
        if record["progress"] == 100:
            victors_of_this_level.add(record["player"]["name"])

    pointercrate_filtered.at[index, "victors"] = victors_of_this_level

    print(pointercrate_filtered.at[index, "name"] , pointercrate_filtered.at[index, "victors"])
    time.sleep(0.4) # i reckon a website this small probably gets very few queries per day compared to other APIs but still, just to be polite
    
    
# write victors to tab-separated values
victor_file = pointercrate_filtered[["name","victors"]]
with open("pointercrate_victors.tsv", "w", encoding="UTF-16") as file:
    for index, row in victor_file.iterrows():
        file.write ( f"{victor_file.at[index, "name"]}\t{'\t'.join(victor_file.at[index, "victors"])}\n" )
