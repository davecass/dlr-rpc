"""
Created on Mon Sep 28 10:54:39 2020

@author: CASSD007

This program uses a stepwise regression function to determine significant variables. It also plots correlations.

"""
import pandas as pd
import numpy as np
import statsmodels.api as sm
import seaborn as sns
import matplotlib.pyplot as plt

def stepwise_selection(X, y, 
                       initial_list=[], 
                       threshold_in=0.08, 
                       threshold_out =0.10, 
                       verbose=False):
    """ Perform a forward-backward feature selection 
    based on p-value from statsmodels.api.OLS
    Arguments:
        X - pandas.DataFrame with candidate features
        y - list-like with the target
        initial_list - list of features to start with (column names of X)
        threshold_in - include a feature if its p-value < threshold_in
        threshold_out - exclude a feature if its p-value > threshold_out
        verbose - whether to print the sequence of inclusions and exclusions
    Returns: list of selected features 
    Always set threshold_in < threshold_out to avoid infinite looping.
    See https://en.wikipedia.org/wiki/Stepwise_regression for the details
    """

    included = list(initial_list)
    
    while True:
        changed=False
        # forward step
        excluded = list(set(X.columns)-set(included))
        new_pval = pd.Series(dtype='float64',index=excluded)
        
        for new_column in excluded:
            print(new_column)
            model = sm.OLS(y, sm.add_constant(pd.DataFrame(X[included+[new_column]]))).fit()
            new_pval[new_column] = model.pvalues[new_column]
        best_pval = new_pval.min()
        
        if best_pval < threshold_in:
            best_feature = new_pval.idxmin()
            included.append(best_feature)
            changed=True
            if verbose:
                print('Add  {:30} with p-value {:.6}'.format(best_feature, best_pval))
        
        if len(included) == 0:
            break

        # backward step
        model = sm.OLS(y, sm.add_constant(pd.DataFrame(X[included]))).fit()
        # use all coefs except intercept
        pvalues = model.pvalues.iloc[1:]
        worst_pval = pvalues.max() # null if pvalues is empty
        print(pvalues)
        print('Worst: ' + str(worst_pval))
        print(pvalues.idxmax())
        if worst_pval > threshold_out:
            changed=True
            worst_feature = pvalues.idxmax()
            included.remove(worst_feature)
            if verbose:
                print('Drop {:30} with p-value {:.6}'.format(worst_feature, worst_pval))
        if not changed:
            break
       
    return included


# Function to compare lists
def list_diff(list1, list2):
    out = [item for item in list1 if not item in list2]
    return out

# Stepwise regression for variable selection
dict_prepped_data = {}
dict_correlations = {}
for model in models:
    mask_control_file = (df_read_control['model'] == model)
    df_control_file_filtered = df_read_control[mask_control_file].copy()
    
    # convert into lists
    list_forced_drivers = df_control_file_filtered['forced_drivers'].values[0].split()   
    list_forecast_drivers = df_control_file_filtered['forecast_drivers'].values[0].split()
    
    # combine lists with no dupes
    list_combined_drivers = list(set(list_forced_drivers) | set(list_forecast_drivers))
    if not df_control_file_filtered['excluded_drivers'].isna().values[0]:
        list_excluded_drivers = df_control_file_filtered['excluded_drivers'].values[0].split()   
        list_combined_drivers = [driver for driver in list_combined_drivers if driver not in list_excluded_drivers]
    target = df_control_file_filtered['drivername'].values
    
    # dataframe for model
    df_model = dict_holdout[model]
    df_correlation = df_model.select_dtypes(include='number').corr()[target]
    dict_correlations[model] = df_correlation
    

    
    # if no variabilty, stepwise regression will fail
    # also will receive error if duplicate drivers are in the list
    # also will receive error if 2 variables have exact same values
    X_check = df_model[list_combined_drivers]
    test_variability = X_check.describe().T.reset_index()
    mask_no_variability = test_variability['min']==test_variability['max']
    list_drop_vars_without_variability = test_variability[mask_no_variability]['index'].tolist()
    list_keep_vars_with_variability = list_diff(list_combined_drivers,list_drop_vars_without_variability)
    X = df_model[list_keep_vars_with_variability]

    y = df_model[target]
    
    keep_variables = stepwise_selection(X=X,y=y,verbose=True)
    
    list_explanatory_variables = [*keep_variables, *list_forced_drivers]
    # remove duplicates
    list_explanatory_variables = list(set(list_explanatory_variables))
    
    list_all_variables = [*['Date'], *target, *list_explanatory_variables, *['ROLE']]

    dict_prepped_data[model] = df_model[list_all_variables]
    
    ##########################################################################
    # Compute the correlation matrix
    '''
    corr = dict_prepped_data[model].corr()
    target_corr = corr[target[0]].sort_values(ascending=False)

    # Generate a mask for the upper triangle
    mask = np.triu(np.ones_like(corr, dtype=bool))
    
    # Set up the matplotlib figure
    f, ax = plt.subplots(figsize=(30, 30))
    
    # Generate a custom diverging colormap
    cmap = sns.diverging_palette(230, 20, as_cmap=True)
    
    # Draw the heatmap with the mask and correct aspect ratio
    sns.heatmap(corr, mask=mask, cmap=cmap, vmax=.3, center=0,
                square=True, linewidths=.5, cbar_kws={"shrink": .5})
    '''
