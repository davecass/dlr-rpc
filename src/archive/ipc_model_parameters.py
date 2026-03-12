
# -*- coding: utf-8 -*-
"""
Created on Thu Jun  8 10:59:18 2023

@author: CASSD007
"""
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Font, Border, PatternFill, numbers
from openpyxl.utils import get_column_letter
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.drawing.image import Image


df_coefficients_all['Park Hours'] = df_coefficients_all.index.str[0:9]
df_coefficients_all['time_of_day'] = df_coefficients_all.index.str[10:15]

df_coefficients_all.insert(0, 'Park Hours', df_coefficients_all.pop('Park Hours'))
df_coefficients_all.insert(1, 'time_of_day', df_coefficients_all.pop('time_of_day'))

def model_fmt(df, sheet_name, write_or_add): 
    # pass keyword args as dictionary
    writer_args = {
        'path': output_file_parameters,
        'mode': write_or_add,  # a=append, w=write
        'engine': 'openpyxl'}

   
    with pd.ExcelWriter(**writer_args) as xlsx:
        df.to_excel(xlsx, sheet_name, index=False)
        ws = xlsx.sheets[sheet_name]
         
        # cell ranges
        value_cells = 'A2:{col}{row}'.format(
            col=get_column_letter(ws.max_column),
            row=ws.max_row)
        all_cells = 'A1:{col}{row}'.format(
            col=get_column_letter(ws.max_column),
            row=ws.max_row)
        title_row = '1'
     
        # index column width
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 12
        for col in range(2,ws.max_column+1):
            ws.column_dimensions[get_column_letter(col)].width = 12
            
     
        # for general styling, one has to iterate over
        # all cells individually
        row_counter = 1
        for row in ws[value_cells]:
            row_counter = row_counter + 1
            for cell in row:
                                
                # number formats
                for col in range(2,ws.max_column-1):
                    ws.cell(row=cell.row,column=col).number_format = '0.00'
                for col in range(ws.max_column-1,ws.max_column+1):
                    ws.cell(row=cell.row,column=col).number_format = '0.00'

        # style title row last, so that headline style
        # wins over index style in top-left cell A1
        for cell in ws[title_row]:
            cell.font=Font(color='FFFFFF', italic=False, bold=True)
            cell.alignment=Alignment(horizontal='left')
            cell.border=Border(left=None, top=None, right=None, bottom=None)
            cell.fill = PatternFill(start_color='808080',end_color='808080',fill_type = "solid")
            
            
model_fmt(df_coefficients_all,'model_parameters','w')