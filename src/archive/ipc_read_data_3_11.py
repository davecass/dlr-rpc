# -*- coding: utf-8 -*-
"""
Created on Thu Jun  1 14:10:18 2023

@author: CASSD007
"""
import pandas as pd
import datetime as dt
import numpy as np

# Set park
park = 'DCA' # DLP or DCA

# Select type of model (only 1 can be 'Y')
hard_tix_only = 'N' # Y or N - run only hard tickets days
not_hard_tix = 'N' # Y or N - run only non-hard ticket days
combined_days = 'Y' # Y or N - run all days

def get_dummies_drop_mode(df,col_to_convert,prefix):
    mode_calc = prefix+'_' + str(df[col_to_convert].mode()[0])
    new_df = pd.get_dummies(df,columns=[col_to_convert],prefix=prefix)
    new_df.drop(columns=[mode_calc],inplace=True)
    return new_df

# Set data path
data_path = '\\\wdw.disney.com\\Data\\IndustrialEngineering\\Data\\Pool\\Dave_Cassatta\\Python\\ipc\\data\\'

output_file_parameters = data_path + f'IPC Model Parameters - {park}.xlsx'
output_file_models = data_path + f'IPC Models - {park}.xlsx'


minimum_obs = 5

# read in actuals
input_ipc = "Info for In-Park Model.xlsx"
input_dlp_sheet = 'DLP In-Parks'
input_dca_sheet = 'DCA In-Parks'

df_dlp = pd.read_excel(data_path + input_ipc,sheet_name=input_dlp_sheet)
df_dca = pd.read_excel(data_path + input_ipc,sheet_name=input_dca_sheet)


df_dlp_hours = df_dlp[['Date','Park Open','Park Close']].copy().rename(columns={'Park Open':'dlr_open','Park Close':'dlr_close'})
df_dca_hours = df_dca[['Date','Park Open','Park Close']].copy().rename(columns={'Park Open':'dca_open','Park Close':'dca_close'})

if park == 'DLP':
    df_input = df_dlp
 
else:
    df_input = df_dca   

# read rpc control file
df_read_control = pd.read_excel(data_path + 'ipc_control_file.xlsx',sheet_name = park)
df_read_control = df_read_control.replace(np.nan, '')

mask_control_file = (df_read_control['forecast_active']==1)
df_control_file_filtered = df_read_control[mask_control_file].copy()


##############################################################################
df_park_hours = pd.merge(df_dlp_hours,
                         df_dca_hours,
                         on='Date')
df_park_hours['DLP_Open_Later_TF'] = df_park_hours.apply(lambda x: 1 if x.dlr_close > x.dca_close else 0, axis='columns')

input_attendance_sheet = 'Paid, Comp, MK'
df_attendance = pd.read_excel(data_path + input_ipc,sheet_name=input_attendance_sheet,skiprows=(8))
df_attendance.rename(columns={'OperDate':'Date'},inplace=True)

df_attendance_mix = pd.merge(df_attendance,
                             df_park_hours,
                             on='Date')

df_attendance_mix = get_dummies_drop_mode(df_attendance_mix,'dlr_open','dlr_open')
df_attendance_mix = get_dummies_drop_mode(df_attendance_mix,'dlr_close','dlr_close')
df_attendance_mix = get_dummies_drop_mode(df_attendance_mix,'dca_open','dca_open')
df_attendance_mix = get_dummies_drop_mode(df_attendance_mix,'dca_close','dca_close')


df_melted = df_input.melt(
                id_vars=['Date', 'Day','Park Open','Park Close','Park Hours','# Hours','Attendance'],
                var_name='time_of_day',
                value_name='ipc')
df_melted = df_melted[df_melted['ipc'].notna()]


# create dow variables
df_melted['dow'] = df_melted['Date'].dt.day_name()

df_melted = pd.get_dummies(df_melted,columns=['dow'],prefix='dow')
df_melted.drop(columns=['dow_Wednesday'],inplace=True)

df_melted = get_dummies_drop_mode(df_melted,'Park Open','open_')

# create monthly variables
df_melted['month'] = df_melted['Date'].dt.month_name()

df_melted = pd.get_dummies(df_melted,columns=['month'],prefix='month')
df_melted.drop(columns=['month_May'],inplace=True)



# add explanatory variables
df_drivers  = pd.merge(df_melted,
                           df_attendance_mix,
                           how = 'left',
                           on = 'Date')

df_drivers['DLP_hard_ticket_TF'] = df_drivers.apply(lambda x: 1 if x['DLP_HardTickets'] > 100
                                                        else 0, axis='columns')
df_drivers['DCA_hard_ticket_TF'] = df_drivers.apply(lambda x: 1 if x['DCA_HardTickets'] > 100
                                                        else 0, axis='columns')



bool_cols = df_drivers.select_dtypes(include=['bool']).columns
df_drivers[bool_cols] = df_drivers[bool_cols].astype(int)



'''
cols = [c for c in df_drivers.columns if c.upper()[:3] != 'DCA']

df_drivers=df_drivers[cols]
'''

# create model names
df_drivers['model'] = df_drivers.apply(lambda x: x['Park Hours'] + '|' + str(x.time_of_day),axis='columns')
active_models = list(df_control_file_filtered['model'].unique())

mask_hard_tix = (df_drivers['DLP_hard_ticket_TF'] == 1) | (df_drivers['DCA_hard_ticket_TF'] == 1)
if hard_tix_only == 'Y':
    df_drivers = df_drivers[mask_hard_tix].copy()
    active_models = list(df_drivers['model'].unique())
elif not_hard_tix == 'Y':
    df_drivers = df_drivers[~mask_hard_tix].copy()
    active_models = list(df_drivers['model'].unique())
    

data_for_models = pd.DataFrame(list(df_drivers['model'].unique()))
df_obs_count = df_drivers.groupby(['model'])['Date'].count()

list_insufficient_data =list(df_obs_count[df_obs_count < minimum_obs].index)

# remove insufficient data models from list
models = [driver for driver in active_models if driver not in list_insufficient_data]

df_drivers_run = df_drivers[df_drivers['model'].isin(models)].copy()

# drop unused variables
df_drivers_run.drop(columns=['time_of_day','Day','Park Hours','# Hours','Attendance'],inplace=True)


dict_drivers = {}
for model in models:
    df = df_drivers_run[df_drivers_run['model']==model]
    dict_drivers[model] = df

dict_coeffs = {}
for model in list_insufficient_data:
    df_2 = df_drivers[df_drivers['model']==model].copy()
    df_2['driver'] = f'{park}_Attnd'  
    df_2['coefficient'] = df_2.apply(lambda x: x['ipc']/x[f'{park}_Attnd'], axis='columns')
    df_default = df_2.groupby(['model','driver'])['coefficient'].mean().reset_index()

    dict_coeffs[model] = df_default    
    
    
    
    