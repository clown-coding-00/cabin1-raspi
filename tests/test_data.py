import pandas as pd
import dataReading

def add_test_data():
    temp_log = []
    column_names = ["current_time", "temp1", "temp2", "temp3", "pressure", "humidity", "vocs"]
    data = pd.read_csv("data/data.csv", header=None, names=column_names) 
    for u in data.itertuples():
        df = dataReading.dataReading(u.current_time, u.temp1,  u.temp2, u.temp3,  u.pressure,  u.humidity,u.vocs )
        temp_log.append(df)
   # df = pd.DataFrame([{"current_time": u.dataPoint['current_time'], "temp1": u.dataPoint['temp1'], "temp2": u.dataPoint['temp2'], "temp3": u.dataPoint['temp3'], "pressure": u.dataPoint['pressure']} for u in temp_log])
    return temp_log

def load_dataframes(file_name, log_columns):
    df = pd.read_csv(file_name, header=None, names=log_columns)  
    return df

