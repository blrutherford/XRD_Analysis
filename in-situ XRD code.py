import matplotlib.font_manager
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import os, re
import numpy as np
from matplotlib.ticker import AutoMinorLocator


'''
Code to plot in-Situ XRD peaks for Dahn Lab 2024 in a stack
have the choice to remove impurity peaks (BeO) from specified 2Theta values
can be modified to remove other peaks
'''
x_offset = -0.4 # zero adjustment
XY_filepath = os.path.join(os.getcwd(), 'Downloads\Work\XRD') # end of RAMP used as start of HOLD by changing filename
ramp_re = re.compile('20240415_LiFun_2ndcycle_41V_([\d]+)C*\.') #input the general name of the file

# set font to a font of your choice
matplotlib.rcParams.update({
    'font.family': 'Arial',
    'font.size': 20,  # Set the global font size
    'font.weight': 'bold',  # Set font weight to bold
    'axes.labelsize': 'large',  # Size for axes labels
    'xtick.labelsize': 'large',  # Size for x-axis tick labels
    'ytick.labelsize': 'large',  # Size for y-axis tick labels
    
})

## Loading files from XY folder into a dictionary where keys are the x axis values
## dict = {plot1: filepath1; plot2: filepath2}
ramp_dict = {}; 
for file in os.listdir(XY_filepath):
    if ramp_re.match(file):
        ramp_dict[int(ramp_re.match(file).group(1))] = os.path.join(XY_filepath, file)
sorted_ramp_keys = sorted(ramp_dict.keys())
sorted_ramp_keys_srs = pd.Series(sorted_ramp_keys, dtype='float64')

## PLOTTING FULL STACK DATA

#plot subplots with different widths
fig, (ax2, ax3, ax4) = plt.subplots(1, 3, figsize=(10,10), gridspec_kw={'width_ratios': [2, 6, 4]}) # initializing plot
# FORMATTING GRAPH
plt.subplots_adjust(wspace=0.1, hspace=0.8, bottom=0.1, top=0.7)
##    set the parameters of plots
ax3.set_xlabel('2Theta (Degree)', fontdict={'family': 'Arial', 'weight': 'bold', 'size': 20})
#set the ticks on the x and y axes
for ax in [ax2, ax3, ax4]:
    ax.tick_params(axis="x", direction="out", length=5, width=2)
    ax.tick_params(axis="y", direction="out", length=5, width=2)
    ax.tick_params(bottom=True, left=False, right=True, top=False)
    ax.tick_params(length=3, which='minor')

#set the minor tick intervals
minor_locator = AutoMinorLocator(2)
minor_locator2 = AutoMinorLocator(2)
minor_locator3 = AutoMinorLocator(2)
ax2.xaxis.set_minor_locator(minor_locator)
ax3.xaxis.set_minor_locator(minor_locator2)
ax4.xaxis.set_minor_locator(minor_locator3)

#create empty list of x and y data to be stored
x = []
y = []

#initialize the offset for each scan
offset = 0

#pick a range of 2theta to average peaks (BeO peak at 44)
max_threshold = 44.3
min_threshold = 43.9

# access the dictionary [startfile: endfile: step]
for i in sorted_ramp_keys[0:36:1]:
    df = pd.read_csv(os.path.join(XY_filepath, ramp_dict[i]), delimiter='\s+', skiprows=range(0,1), names=['x', 'y']) #read the csv files into a dataframe
    df['y'] = df['y'] * 10 # increases the intenisty of the peaks
    df['y'] += offset
    offset += 200 #adds an offset to the y values of each file to create a stacked plot
    x_vals = df['x']
    y_vals = df['y']
    
    #filter the intensities of the specified peaks and replace with averages
    mask = (x_vals>= min_threshold) & (x_vals<=max_threshold)
    if i < 20:  #use only if the values of the impurity overlap with a shifting peak
                #otherwise just take it out of the if statement
        y_vals_filtered = y_vals[mask]
        avg = np.mean(y_vals_filtered) - 100 #subtract a value to make it blend in the plot
        df.loc[mask, 'y'] = avg
    elif i > 27:
        #repeat only if needed
        y_vals_filtered = y_vals[mask]
        avg = np.mean(y_vals_filtered) - 100
        df.loc[mask, 'y'] = avg
    #add the values to the list
    x.extend(df['x'])
    y.extend(df['y'])

    #add empty data to the end of the list so python creates the stacking pattern
    x.append(np.nan)
    y.append(np.nan)
    

# Plotting
ax2.plot(x, y, markersize=0.5, color='k')
ax3.plot(x, y, markersize=0.5, color='k')
ax4.plot(x, y, markersize=0.5, color='k')

ax2.set_xlim(15, 17)
ax2.set_ylim(0, 10000)

ax3.set_xlim(30.5, 45.5)
ax3.xaxis.set_ticks(np.arange(31, 47, 2))
ax3.set_ylim(0, 10000)

ax4.set_xlim(54.5, 65.5)
ax4.xaxis.set_ticks(np.arange(55, 67, 2))
ax4.set_ylim(0, 10000)

ax3.set_yticks([])
ax2.set_yticks([])
ax4.set_yticks([])
plt.show()
