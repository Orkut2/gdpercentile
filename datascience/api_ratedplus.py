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

pointercrate_response100 = urllib.request.urlopen(urllib.request.Request("https://pointercrate.com/api/v2/demons/listed/?limit=100",headers={"User-Agent":"GD Percentile Calculator"}))
pointercrate100 = pd.read_json(pointercrate_response100)
pointercrate_response150 = urllib.request.urlopen(urllib.request.Request("https://pointercrate.com/api/v2/demons/listed/?limit=50&after=100",headers={"User-Agent":"GD Percentile Calculator"}))
pointercrate150 = pd.read_json(pointercrate_response150)

# full dump of all info on the top 150 levels
pointercrate_dump = pd.concat([pointercrate100, pointercrate150],ignore_index=True)

# hardcoding UNSC and TS2L
for index, row in pointercrate_dump.iterrows():
  if row["level_id"] == 10887708:
    pointercrate_dump.at[index, "name"] = "Unnerfed Sakupen Circles"
  if row["level_id"] == 132854166:
    pointercrate_dump.at[index, "name"] = "Thinking Space II Legacy"

# filtered for only what i care about
ratedplus_filtered = pointercrate_dump[["id", "position", "name", "verifier"]]

# change verifier column from dictionary to only verifier name
ratedplus_filtered["verifier"] = ratedplus_filtered["verifier"].str["name"]

# iterate: for every entry in ratedplus_filtered,
    # add the verifier's name to the set of victors
    # if not a member, add the verifier's name as a victor
    # add all victors that are not in the set of victors

ratedplus_filtered["victors"] = None

for index, row in ratedplus_filtered.iterrows():
    victors_of_this_level = set()
    victors_of_this_level.add(row["verifier"])
    pointercrate_response_demondata = urllib.request.urlopen(urllib.request.Request(f"https://pointercrate.com/api/v2/demons/{row['id']}/",headers={"User-Agent": "GD Percentile Calculator"}))
    pointercrate_demondata = pd.read_json(pointercrate_response_demondata)
    pointercrate_victors = pointercrate_demondata["data"]["records"]
    for record in pointercrate_victors:
        if record["progress"] == 100:
            victors_of_this_level.add(record["player"]["name"])

    ratedplus_filtered.at[index, "victors"] = victors_of_this_level

    time.sleep(0.4) # i reckon a website this small probably gets very few queries per day compared to other APIs but still, just to be polite

# write victors to tab-separated values
victor_file = ratedplus_filtered[["name","victors"]]
with open("victors_ratedplus.tsv", "w", encoding="UTF-16") as file:
    for index, row in victor_file.iterrows():
        file.write ( f"{victor_file.at[index, "name"]}\t{'\t'.join(victor_file.at[index, "victors"])}\n" )
