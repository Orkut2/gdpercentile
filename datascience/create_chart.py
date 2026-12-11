import numpy as np
import pandas as pd
import matplotlib.pyplot as mpl
from math import log
import urllib.request

# create pandas series
# columns: rank, accum_victors

total_victors = np.array([],dtype=int)
inc_victors = np.array([],dtype=int)
unique_victors = set()
with open("victors_claude.tsv", "r", encoding="UTF-8") as file:
    for line in file:
        a = line.rstrip().split('\t')  # split tsv to array 
        a.pop(0)  # level title
        old_leng = len(unique_victors)
        unique_victors.update(a)
        new_leng = len(unique_victors)
        total_victors = np.append(total_victors, len(unique_victors))
        inc_victors = np.append(inc_victors, new_leng - old_leng)

data_end = len(total_victors)

# fitting only ranks 11-150 because the top 10 have such noisy data that they mess with the results

def logpower(a,b):
    return np.array([ (a * log(x)**b) for x in range(11,data_end+1) ])

def fit_error(test_curve):
    errors = np.array( test_curve - total_victors[10:] )
    if min(errors) < 0:
        return np.inf
    return sum(np.array( errors**2 ))/len(errors)


#recursively zoom in by a factor of 3 toward the minimum (because 3 is odd so it has a center)

coarse=3
map_size = 3**coarse

#start at 0-9 on both axes
a_center = 4.5
b_center = 4.5
scale = 9/map_size

spread = np.inf
while spread >= 0.1: #change this value to require better or faster fit
    best_so_far = np.inf
    best_i = 0
    best_j = 0
    
    error_map = np.zeros((1 + map_size,1 + map_size))
    a_bound = a_center - (map_size/2)*scale
    b_bound = b_center - (map_size/2)*scale

    i=0
    j=0
    while i<=map_size:
        while j<=map_size:
            error_map[i][j] = fit_error( logpower(a_bound + i*scale , b_bound + j*scale) )
            if error_map[i][j] < best_so_far:
                best_so_far = error_map[i][j]
                best_i = i
                best_j = j
            j+=1
        j=0
        i+=1

    finite_errors = error_map[np.isfinite(error_map)] #the best fit that doesn't go under by definition is on the edge, so no amount of zooming will ever eliminate infs
    spread = max(finite_errors) - min(finite_errors)
    a_center = a_bound + best_i*scale
    b_center = b_bound + best_j*scale
    scale *= 1/3

a = a_center
b = b_center
print(f"a = {a} ; b = {b} ; error = {fit_error(logpower(a,b))}")
best_estimate = logpower(a,b)

mpl.plot( range(11,data_end+1) , total_victors[10:] )
mpl.plot( range(11,data_end+1) , best_estimate )
mpl.title("Cumulative unique victors vs. list rank")
mpl.xlabel("List rank")
mpl.ylabel("Cumulative unique victors")
mpl.savefig("chart_local_fit.png")

# fetch the number of extreme demons live from AREDL
endpoint = "https://api.aredl.net/v2/api/aredl/levels"
gdpc = {"User-Agent":"GD Percentile Calculator"}
req = urllib.request.urlopen(urllib.request.Request(endpoint, headers=gdpc))
number_of_extreme_demons = int((pd.read_json(req)["status"] == "MainList").sum())

# algorithm to find the best fit log-power law
# because players typically jump in layers of 2/3 - 1/3 of their current hardest's rank
# and there's exponential decay on how many of them succeed
mpl.figure()
mpl.xlim(0,2000)
extrapolation = np.array([ (a*log(x)**b) for x in range(11,2001) ])
mpl.plot( range(11,data_end+1) , total_victors[10:] )
mpl.plot( range(11,2001) , extrapolation )
final_estimate = int(round(a * log(number_of_extreme_demons)**b))
mpl.plot( [number_of_extreme_demons, number_of_extreme_demons] , [0, max(extrapolation)] )
mpl.text(number_of_extreme_demons, final_estimate, f" {final_estimate}")
mpl.title("Extrapolated victors for all extreme demons")
mpl.xlabel("List rank")
mpl.ylabel("Cumulative unique victors")
mpl.savefig("chart_extrapolation.png")
