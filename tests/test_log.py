import dataReading
import pathlib
import datetime
import time
import csv
import random


temp_log = []
columns = ["current_time", "temp1", "temp2", "temp3", "pressure", "humidity", "vocs"]
def test_log(dataFolder):
    curr_time = time.strftime("%H:%M:%S") 
    today= datetime.datetime.today()
    print(f"date: {today}")
    print(len(temp_log))
    temp1, temp2, temp3, pressure, humidity, vocs = 0,0,0,0,0, 0## mock sensors data
    curr_data = dataReading.dataReading(curr_time, temp1, temp2, temp3, pressure, humidity, vocs)
    temp1, temp2, temp3, pressure, humidity, vocs = 0,0,0,0,0, 0## mock sensors data 
    if(len(temp_log)> 300):
        temp_log.pop()
    else: temp_log.append(curr_data)
    # Check today's date
    date = f"{dataFolder}/{today.year}-{today.month}-{today.day}-sensor-data.csv"
    file_path = pathlib.Path(date)
    if not file_path.is_file():
        write_data_csv(file_name=file_path, data_list=temp_log)
    return 





def write_data_csv(file_name, data_list):
    with open(file_name, 'w', encoding='utf8', newline='') as output_file:
        fc = csv.DictWriter(output_file, fieldnames=columns )
        fc.writeheader()
        for datapoint in data_list:
               fc.writerow(datapoint.dataPoint)
