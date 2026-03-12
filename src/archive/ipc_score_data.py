# -*- coding: utf-8 -*-
"""
Created on Thu Jun  1 14:10:18 2023

@author: CASSD007
"""

import pandas as pd
import datetime as dt
import numpy as np

park = 'DCA' # DLP or DCA

data_path = '\\\wdw.disney.com\\Data\\IndustrialEngineering\\Data\\Pool\\Dave_Cassatta\\Python\\ipc\\data\\'
output_file = data_path + f'IPC Forecast - {park}.xlsx'
input_parameters = f"IPC Model Parameters - {park}.xlsx"

# read in values
input_ipc = "Info for Scoring In-Park Model Mel.xlsx"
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

# read in parameters
df_parameters = pd.read_excel(data_path + input_parameters)
df_parameters.drop(columns=['holdout_mape','fit_mape'],inplace=True)

df_parameters_by_driver = df_parameters.melt(
                id_vars=['Park Hours','time_of_day'],
                var_name='drivername',
                value_name='coefficient')

###############################################################################
df_park_hours = pd.merge(df_dlp_hours,
                         df_dca_hours,
                         on='Date')

input_attendance_sheet = 'Paid, Comp, MK'
df_attendance = pd.read_excel(data_path + input_ipc,sheet_name=input_attendance_sheet,skiprows=(8))
df_attendance.rename(columns={'OperDate':'Date'},inplace=True)

df_attendance_mix = pd.merge(df_attendance,
                             df_park_hours,
                             on='Date')

df_attendance_mix = pd.get_dummies(df_attendance_mix,columns=['dlr_open'],prefix='dlr_open')
df_attendance_mix = pd.get_dummies(df_attendance_mix,columns=['dlr_close'],prefix='dlr_close')
df_attendance_mix = pd.get_dummies(df_attendance_mix,columns=['dca_open'],prefix='dca_open')
df_attendance_mix = pd.get_dummies(df_attendance_mix,columns=['dca_close'],prefix='dca_close')


df_melted = df_input.copy()


# create dow variables
df_melted['dow'] = df_melted['Date'].dt.day_name()

df_melted = pd.get_dummies(df_melted,columns=['dow'],prefix='dow')

if 'dow_Wednesday' in df_melted.columns:
    df_melted.drop(columns=['dow_Wednesday'],inplace=True)


# create monthly variables
df_melted['month'] = df_melted['Date'].dt.month_name()

df_melted = pd.get_dummies(df_melted,columns=['month'],prefix='month')

if 'month_May' in df_melted.columns:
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
df_drivers['Intercept'] = 1 

df_by_driver = df_drivers.melt(
                id_vars=['Date', 'Day','Park Open','Park Close','Park Hours','# Hours','Attendance'],
                var_name='drivername',
                value_name='value')

df_by_driver = df_by_driver[df_by_driver['value'] != 0]

###############################################################################
df_add_parameters = pd.merge(df_by_driver,
                             df_parameters_by_driver,
                             how='left',
                             on=['Park Hours','drivername'])
df_park_hours['DLP_Open_Later_TF'] = df_park_hours.apply(lambda x: 1 if x.dlr_close > x.dca_close else 0, axis='columns')

df_add_parameters['contribution'] = df_add_parameters.apply(lambda x: x.coefficient * x.value, axis='columns')

df_forecast = df_add_parameters.groupby(['Date','Park Hours','time_of_day'])['contribution'].sum().reset_index()
df_forecast.rename(columns={'contribution':'predicted_ipc'},inplace=True)

# prepare for output
df_forecast.sort_values(['time_of_day'],inplace=True)
df_forecast_pivot_a = pd.pivot_table(df_forecast,
                                   values ='predicted_ipc',
                                   columns='time_of_day',
                                   index=['Date','Park Hours']).reset_index()


df_forecast_pivot = pd.merge(df_input,
                            df_forecast_pivot_a,
                            how = 'left',
                            on=['Date','Park Hours'])


df_forecast_pivot['Date'] = df_forecast_pivot.apply(lambda x: x['Date'].date(), axis='columns')
#df_forecast_pivot['Date'] = df_forecast_pivot.apply(lambda x: x['Date'].strftime("%m/%d/%Y"), axis='columns')


###############################################################################
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule, FormulaRule, Rule
from openpyxl.styles import Alignment, Font, Border, PatternFill, numbers, Side
from openpyxl.utils import get_column_letter
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.drawing.image import Image
from openpyxl.styles.differential import DifferentialStyle

all_border = Border(left=Side(style='thin'), 
                     right=Side(style='thin'), 
                     top=Side(style='thin'), 
                     bottom=Side(style='thin'))

# Define cell formatting as a DifferentialStyle object
fill_black = PatternFill(start_color='1B1212', end_color='1B1212', fill_type='solid')
fill_gray = PatternFill(start_color='DDDDDD', end_color='DDDDDD', fill_type='solid')
font = Font(bold=True, color='FFFFFF')
dxf=DifferentialStyle(font=font ,fill=fill_black)

def forecast_fmt(df, sheet_name, write_or_add): 
    # pass keyword args as dictionary
    writer_args = {
        'path': output_file,
        'mode': write_or_add,  # a=append, w=write
        'engine': 'openpyxl'}

   
    with pd.ExcelWriter(**writer_args) as xlsx:
        df.to_excel(xlsx, sheet_name, index=False)
        ws = xlsx.sheets[sheet_name]
              
        # cell ranges
        value_cells = 'A2:{col}{row}'.format(
            col=get_column_letter(ws.max_column),
            row=ws.max_row)
        title_row = '1'
     
        max_column_letter = get_column_letter(ws.max_column)

        # index column width
        ws.column_dimensions['A'].width = 13
        ws.column_dimensions['B'].width = 7
        ws.column_dimensions['C'].width = 12
        ws.column_dimensions['D'].width = 12
        ws.column_dimensions['E'].width = 12
        ws.column_dimensions['F'].width = 8
        ws.column_dimensions['G'].width = 11
        for col in range(8,ws.max_column+1):
            ws.column_dimensions[get_column_letter(col)].width = 7

        ws.conditional_formatting.add(f'H2:AN2', 
                                      Rule(type='top10', rank=1, bottom=False, percent=True, 
                                                 dxf=dxf))
        
        # for general styling, one has to iterate over
        # all cells individually
        row_counter = 1
        for row in ws[value_cells]:
            row_counter = row_counter + 1
            
            ws.conditional_formatting.add(f'H{row_counter}:{max_column_letter}{row_counter}', 
                                      Rule(type='top10', rank=1, bottom=False, percent=True, 
                                                 dxf=dxf))
                    
            for cell in row:       
                cell.border = all_border
                cell.alignment=Alignment(horizontal='center')                      
                # number formats
                for col in [1]:
                    ws.cell(row=cell.row,column=col).number_format = 'm/d/yyyy;@'  # notice the ';@'
                for col in range(7,ws.max_column+1):

                    ws.cell(row=cell.row,column=col).number_format = '#,##0'
                    if cell.value == '':
                        cell.fill = fill_gray
                    
        # style title row last, so that headline style
        # wins over index style in top-left cell A1
        for cell in ws[title_row]:
            cell.font=Font(color='000000', italic=False, bold=True)
            cell.alignment=Alignment(horizontal='center')
            #cell.border=Border(left=None, top=None, right=None, bottom=None)
            cell.fill = PatternFill(start_color='D9E1F2',end_color='D9E1F2',fill_type = "solid")

        ws.conditional_formatting.add(f'H2:{max_column_letter}{ws.max_row}',
             ColorScaleRule(start_type='min', start_color='63BE7B',
                            mid_type = 'percentile', mid_value= 50, mid_color = 'FFEB84',
                            end_type='max', end_color='F8696B')
                           )   
        
        ws.conditional_formatting.add(f'F2:F{ws.max_row}',
             ColorScaleRule(start_type='min', start_color='63BE7B',
                            mid_type = 'percentile', mid_value= 50, mid_color = 'FFEB84',
                            end_type='max', end_color='F8696B')
                           )   
            
        ws.conditional_formatting.add(f'G2:G{ws.max_row}',
             ColorScaleRule(start_type='min', start_color='63BE7B',
                            mid_type = 'percentile', mid_value= 50, mid_color = 'FFEB84',
                            end_type='max', end_color='F8696B')
                           )   
            
        ws.freeze_panes = ws['H2']

forecast_fmt(df_forecast_pivot,park,'w')