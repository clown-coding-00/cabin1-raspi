import matplotlib.pyplot as plt
import time
import matplotlib
import itertools
import datetime
from PIL import Image
import pandas as pd
import load_data_for_tests
import dataReading
import numpy as np
from matplotlib.ticker import (MultipleLocator, AutoMinorLocator)
PALETTE = {
    "black": "#000000",
    "white": "#ffffff",
    "red": '#c51d4a',
    "green": "#6ac146",
    "dark-green": '#009b3a',
}
log_columns = ["current_time", "temp1", "temp2", "temp3", "pressure", "humidity", "vocs"]


def drawPlotsFromCSV(csv_file_path, figure_path, column_names):
    matplotlib.use('agg')
# Create 2 rows, 1 column (sharex=True aligns their x-axes)
    plt.style.use('dark_background')
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(10, 4))
    #plt.style.use('dark_background')
    current_time = time.strftime("%H:%M:%S")
    df = pd.read_csv(csv_file_path, header=None, names=column_names)  
    l1 = ax1.plot(df["current_time"], df["temp2"], c = PALETTE["red"], label ="Basement")
    l2 = ax1.plot(df["current_time"], df["temp3"], c = PALETTE["dark-green"], label="Cabin")
    l3 = ax1.plot(df["current_time"], df["temp1"], c = PALETTE['white'], label = "Stove")
    ax1.set_xlabel("Time")
    ax1.set_ylabel("Temperature °F")
    ax1.grid(True)
    ax1.set_title("Previous 24 hours temperature readings")
    ax1.legend( bbox_to_anchor=(1, 1), loc="upper left")
    ax2.plot(df["current_time"], df["pressure"], c = PALETTE["dark-green"])
    ax2.set_ylim(0,2000)
    ax2.set_xlabel("Time")
    ax2.set_ylabel("hPa ")
    ax2.set_title("Pressure over past 24 hours")
    ax2.grid(True)
    ax2.set_title("Previous 24 hour Pressure readings")
    fig.tight_layout()
    plt.style.use('dark_background')
    
# Add to bottom-right corner of the figure
    fig.text(
    0.05,
    0.05,
    f"Generated: {current_time}",
    ha="right",
    va="bottom",
    fontsize=8,
    color="white")

# Add to bottom-right corner of the figure  
    plt.savefig(figure_path, dpi=100)
    plt.close() 



def load_dataframes(file_name):
    df = pd.read_csv(file_name, header=None, names=log_columns)  
    return df

def setPlotProperties(df, figure_path):
    # Create 2 rows, 1 column (sharex=True aligns their x-axes)
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(10, 4))
    current_time = time.strftime("%H:%M:%S")
    x_hours, y_temp1 = format_time(df, "temp1")
    x_hours, y_temp2 = format_time(df, "temp2")
    x_hours, y_temp3 = format_time(df, "temp3")
    y_max = max(itertools.chain(y_temp1, y_temp2, y_temp3))+100
    y_min = min(itertools.chain(y_temp1, y_temp2, y_temp3))-100
    # Keep only readings within the [0, 24) hour window and sort chronologically
    ax1.plot(x_hours,y_temp1,color=PALETTE["dark-green"],marker="o",label= "Stove", markersize=1, linewidth=1.5)
    ax1.plot(x_hours,y_temp2,color=PALETTE["red"],marker="o",label= "Crawlspace", markersize=1, linewidth=1.5)
    ax1.plot(x_hours,y_temp3,color=PALETTE["white"],marker="o",label= "Cabin", markersize=1, linewidth=1.5)
    fig.text( 0.05,0.01,f"Generated: {current_time}",ha="left",va="bottom",fontsize=8,color="white",)
    ax1.set_xlabel("Time (Hours)")
    ax2.set_ylim(y_min, 1000)
    ax1.set_xlim(0,24)
    fig.tight_layout()
    ax1.set_xlabel("Time")
    ax1.xaxis.set_major_locator(MultipleLocator(1))
    ax1.xaxis.set_major_formatter('{x:.0f}')
    ax1.xaxis.set_minor_locator(MultipleLocator(0.5))
    ax1.legend(labels = ["Stove", "Crawlspace","Cabin"], bbox_to_anchor=(1, 1), loc="upper left")
    ax1.set_ylabel("Temperature °F")
    ax1.grid(True)
    ax1.set_title("Pressure over past 24 hours")
    x_hours, y_pressure = format_time(df, "pressure")
    ## Pressure Plot
    ax2.plot( x_hours, y_pressure,color=PALETTE["dark-green"], marker="o", markersize=1, linewidth=1.5)
    ax2.set_xlim(0, 24)
    ax2.set_ylim(min(y_pressure)-100, max(y_pressure)+100)
    ax2.xaxis.set_major_locator(MultipleLocator(1))
    ax2.xaxis.set_minor_locator(MultipleLocator(0.5))
    ax2.xaxis.set_major_formatter('{x:.0f}')
    ax2.grid(True)
    ax2.set_xlabel("Time (Hours)")
    ax2.set_ylabel("hPa")
    ax2.set_title("Pressure over past 24 hours")
    fig.tight_layout()
    plt.savefig(figure_path, dpi=100) 
    plt.close()
    return

def drawPlotsFromTempLog(temp_log, figure_path):
    print(f"Drawing Plot at {datetime.datetime.now()}")

    matplotlib.use('agg')
    #current_time = time.strftime("%H:%M:%S")
    plt.style.use('dark_background')
    #df = load_dataframes("data/data.csv") ## For testing
    #df = pd.DataFrame([{"current_time": u.dataPoint['current_time'], "temp1": u.dataPoint['temp1'], "temp2": u.dataPoint['temp2'], "temp3": u.dataPoint['temp3'], "pressure": u.dataPoint['pressure']} for u in temp_log])
    if(len(temp_log)<1 ):  # load previous data 
        temp_log=load_data_for_tests.loadYesterdayData()
    df = pd.DataFrame([{"current_time": u.dataPoint['current_time'], "temp1": u.dataPoint['temp1'], "temp2": u.dataPoint['temp2'], "temp3": u.dataPoint['temp3'], "pressure": u.dataPoint['pressure']} for u in temp_log])
    if len(df) < 1:
        ## If length of df is not large enough to graph then save fig and close
        plt.savefig(figure_path, dpi=100) 
        plt.close()
        return None
    else:
        print(f"df = {len(df)}")
        print(f"{df.head()}")
        setPlotProperties(df, figure_path=figure_path)
        return df.iloc[:5]
   


def format_x_data(df):
    ts = pd.to_datetime(df["current_time"], format="%H:%M:%S")
    hour_float = ts.dt.hour + ts.dt.minute / 60.0 + ts.dt.second / 3600.0
    mask = (hour_float >= 0) & (hour_float < 24)
    x_hours = hour_float[mask]
    return x_hours, mask

def format_time(df, value):
    x_hours, mask = format_x_data(df=df)
    y = df.loc[mask, value]
    order = np.argsort(x_hours.to_numpy())
    x_hours = x_hours.iloc[order]
    y_data = y.iloc[order]
    return x_hours, y_data
