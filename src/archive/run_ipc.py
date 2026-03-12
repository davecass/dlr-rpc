"""
This program runs all programs required for the RPC modeling process.
"""

# Set program path
program_path = '\\\wdw.disney.com\\Data\\IndustrialEngineering\\Data\\Pool\\Dave_Cassatta\\Python\\ipc\\programs\\ipc_DLR_Python_3_11\\'
#program_path = 'C:\\Users\\cassd007\\OneDrive - The Walt Disney Company\\Desktop\\ipc\\programs\\'

exec(open(program_path + 'ipc_read_data_3_11.py').read())
exec(open(program_path + 'ipc_holdout.py').read())
exec(open(program_path + 'ipc_variable_selection_3_11.py').read())
exec(open(program_path + 'ipc_regression_3_11.py').read())
exec(open(program_path + 'ipc_model_parameters.py').read())
exec(open('\\\wdw.disney.com\\Data\\IndustrialEngineering\\Data\\Pool\\Dave_Cassatta\\Python\\ipc\\programs\\ipc_output.py').read())
