# -*- coding: utf-8 -*-
"""
Created on Wed Mar 29 10:16:56 2023

@author: CASSD007
"""

from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Font, Border, PatternFill, numbers
from openpyxl.utils import get_column_letter
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.drawing.image import Image


def coef_fmt(df, sheet_name, write_or_add): 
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
        all_cells = 'A1:{col}{row}'.format(
            col=get_column_letter(ws.max_column),
            row=ws.max_row)
        title_row = '1'
     
        # index column width
        ws.column_dimensions.width = 12
        ws.column_dimensions['A'].width = 40
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 12

     
        # for general styling, one has to iterate over
        # all cells individually
        row_counter = 1
        for row in ws[value_cells]:
            row_counter = row_counter + 1
            for cell in row:
                                
                # number formats
                for col in [2]:
                    ws.cell(row=cell.row,column=col).number_format = '0.00'
                for col in [3]:
                    ws.cell(row=cell.row,column=col).number_format = '0.000'
                  
                  
        # style title row last, so that headline style
        # wins over index style in top-left cell A1
        for cell in ws[title_row]:
            cell.font=Font(color='FFFFFF', italic=False, bold=True)
            cell.alignment=Alignment(horizontal='left')
            cell.border=Border(left=None, top=None, right=None, bottom=None)
            cell.fill = PatternFill(start_color='808080',end_color='808080',fill_type = "solid")

    #xlsx.close()


def mape_fmt(df, sheet_name, write_or_add): 
    # pass keyword args as dictionary
    writer_args = {
        'path': output_file_models,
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
        ws.column_dimensions['A'].width = 10
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
     
        # for general styling, one has to iterate over
        # all cells individually
        row_counter = 1
        for row in ws[value_cells]:
            row_counter = row_counter + 1
            for cell in row:
                # number formats
                for col in [2,3]:
                    ws.cell(row=cell.row,column=col).number_format = '0.00'
                
                  
        # style title row last, so that headline style
        # wins over index style in top-left cell A1
        for cell in ws[title_row]:
            cell.font=Font(color='FFFFFF', italic=False, bold=True)
            cell.alignment=Alignment(horizontal='left')
            cell.border=Border(left=None, top=None, right=None, bottom=None)
            cell.fill = PatternFill(start_color='808080',end_color='808080',fill_type = "solid")

    #xlsx.close()



new_workbook = 'Y'
for model in models:
    if new_workbook == 'Y':
        write_add_switch = 'w'
    else:
         write_add_switch = 'a'
    df_coef = dict_coeffs[model]
    df_coef = df_coef.sort_values('driver')
    
    # create file friendly name
    file_model_name = model.replace(':','_')
    file_model_name = file_model_name.replace('|','_')

    coef_fmt(df_coef,file_model_name,write_add_switch)
    df_mape = df_mape_all[df_mape_all['model']==model]
    mape_fmt(df_mape,file_model_name+'_MAPE','a')
    new_workbook = 'N'
   
    
    
wb = load_workbook(output_file)
for model in models:
    # create file friendly name
    file_model_name = model.replace(':','_')
    file_model_name = file_model_name.replace('|','_')

    ws = wb[file_model_name+'_MAPE']
    my_png_1 = Image(data_path+file_model_name+"_residual_plot.png")
    ws.add_image(my_png_1, 'A4')
    my_png_2 = Image(data_path+file_model_name+"_forecast_plot.png")
    ws.add_image(my_png_2, 'S4')
wb.save(output_file)




