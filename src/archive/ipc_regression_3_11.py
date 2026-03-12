# -*- coding: utf-8 -*-
"""
Created on Mon Sep 28 10:54:39 2020

@author: CASSD007

This program identifies outliers, tests the regression model, and creates a final model using all available data.

"""


import matplotlib.pyplot as plt
import numpy as np
from sklearn import datasets, linear_model
from sklearn.metrics import mean_squared_error, r2_score
import statsmodels.api as sm
import matplotlib
from sklearn.linear_model import RidgeCV, LassoCV, Ridge, Lasso
from scipy import stats
    
def mean_absolute_percentage_error(y_true, y_pred): 
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    return np.mean(np.abs((y_true - y_pred) / y_true)) * 100

##############################################################################
# Find outliers   
dict_prepped_data_no_outliers = {}
outliers_removed = {}
for model in models:
    print(model)
    business_dt = dict_prepped_data[model]['Date']
    df_group_prepped_data = dict_prepped_data[model].drop(columns=['Date','ROLE'])
    
    X = df_group_prepped_data.iloc[:,1:].copy()
    y = df_group_prepped_data.iloc[:,0].copy()
    
    # Create linear regression object
    regr = linear_model.LinearRegression()
    
    # Train the model using the training sets
    regr.fit(X, y)
    
    # Make predictions using the testing set
    y_pred = regr.predict(X)
    
    residual = (y_pred - y).rename("Residual",inplace=True)
    percent_error = (residual/y).rename("Percent_Error",inplace=True)
    
    # calculate z score
    z = np.abs(stats.zscore(residual))

    outlier_check = pd.concat([business_dt, pd.Series(z,name='z')], axis=1)
    outlier_add = pd.merge(dict_prepped_data[model],
                           outlier_check,
                           how='left',
                           on = 'Date')
    
    # drop is z score > 3 (5)
    mask_outlier_add = outlier_add['z'] < 100 
    dict_prepped_data_no_outliers[model] = outlier_add[mask_outlier_add].drop(columns=['z'])
    outliers_removed[model] = outlier_add[~mask_outlier_add]
   

dict_prepped_data_no_outliers = dict_prepped_data


##############################################################################
# Train/Test Model
#test_coeffs = {}
df_holdout_mape = pd.DataFrame(columns=['model','holdout_mape'])
for model in models:
    print('model ' + model)
    df_group_prepped_data = dict_prepped_data_no_outliers[model]
    mask_train = df_group_prepped_data['ROLE'] =='TRAIN'
    mask_test = df_group_prepped_data['ROLE'] =='TEST'
    
    # Splitting the dataset into the Training set and Test set
    train = df_group_prepped_data[mask_train].drop(columns=['Date','ROLE'])
    test = df_group_prepped_data[mask_test].drop(columns=['Date','ROLE'])
    
    # Split the data into training/testing sets
    X_train = train.iloc[:,1:].copy()
    X_test = test.iloc[:,1:].copy()
    
    # Split the targets into training/testing sets
    y_train = train.iloc[:,0].copy()
    y_test = test.iloc[:,0].copy()
    
    # Create linear regression object
    regr = linear_model.LinearRegression()
    
    # Train the model using the training sets
    regr.fit(X_train, y_train)
    
    # Make predictions using the testing set
    y_pred = regr.predict(X_test)
    
    # fit metrics
    MAPE = mean_absolute_percentage_error(y_test, y_pred)
    print('Holdout MAPE: %.2f' % MAPE)
    print('Coefficient of determination: %.2f'
          % r2_score(y_test, y_pred))
    
    #df_holdout_mape = df_holdout_mape.append({'model':model,'holdout_mape':MAPE},ignore_index = True)
    
    new_row = pd.DataFrame([{'model': model, 'holdout_mape': MAPE}])
    df_holdout_mape = pd.concat([df_holdout_mape, new_row], ignore_index=True)
    
    '''
    # calculate p_values - by default OLS does not have intercept
    X_train_OLS = X_train.copy()
    X_train_OLS['Intercept'] = 1.
    mod = sm.OLS(y_train,X_train_OLS,hasconst=True)
    fii = mod.fit()
    #p_values = fii.summary2().tables[1]['P>|t|']
    p_values = fii.pvalues

    intercept_row = pd.DataFrame({'driver':'Intercept', 'coefficient':regr.intercept_, 'p_value':p_values['Intercept']},index =[0]) 
    coeff=pd.DataFrame(zip(X_train.columns,regr.coef_,p_values.drop('Intercept')),columns =['driver', 'coefficient', 'p_value'])
    
    #append row to the dataframe
    coeff = pd.concat([intercept_row, coeff]).reset_index(drop = True)

    test_coeffs[model] = coeff
    '''

##############################################################################
# Full Model
#dict_coeffs = {}
df_fit_mape = pd.DataFrame(columns=['model','fit_mape'])
df_coefficients = pd.DataFrame()

for model in models:
    print(model)
    business_dt = dict_prepped_data_no_outliers[model]['Date'].reset_index(drop=True)
    df_group_prepped_data = dict_prepped_data_no_outliers[model].drop(columns=['Date','ROLE']).reset_index(drop=True)
    
    X = df_group_prepped_data.iloc[:,1:].copy()
    y = df_group_prepped_data.iloc[:,0].copy()
    
    # Create linear regression object
    regr = linear_model.LinearRegression(fit_intercept=True)
    
    # Train the model using the training sets
    regr.fit(X, y)
    
    # Make predictions using the testing set
    y_pred = regr.predict(X)
    
    residual = (y_pred - y).rename("Residual",inplace=True)
    percent_error = (residual/y).rename("Percent_Error",inplace=True)
    fit_MAPE = abs(percent_error).mean()*100
    print('Fit MAPE: %.2f' % fit_MAPE)
    #df_fit_mape = df_fit_mape.append({'model':model,'fit_mape':fit_MAPE},ignore_index = True)
    
    new_row = pd.DataFrame([{'model': model, 'fit_mape': fit_MAPE}])
    df_fit_mape = pd.concat([df_fit_mape, new_row], ignore_index=True)

    # create file friendly name
    file_model_name = model.replace(':','_')
    file_model_name = file_model_name.replace('|','_')

    
    model_plot = pd.concat([business_dt, y, pd.Series(y_pred,name='y_pred'), residual, percent_error], axis=1)
    '''
    plt.figure(figsize=(12, 8))
    plt.plot(business_dt, y, label='Actual')
    plt.plot(business_dt, y_pred, label = 'Predicted')
    plt.scatter(business_dt, residual, alpha=0.5)
    plt.xticks(rotation=30)
    plt.ylabel('Guests Carried')
    plt.title('Actual vs. Prediction')
    plt.legend()
    plt.savefig(data_path+file_model_name+"_forecast_plot.png", dpi = 100)
    plt.show()
    
    plt.figure(figsize=(12, 8))
    plt.scatter(business_dt, percent_error, alpha=0.5)
    plt.ylabel('Percent Error')
    # after plotting the data, format the labels
    current_values = plt.gca().get_yticks()
    # using format string '{:.0f}' here but you can choose others
    plt.gca().set_yticklabels(['{:,.0%}'.format(x) for x in current_values])
    plt.savefig(data_path+file_model_name+"_residual_plot.png", dpi = 100)
    plt.show()
    '''
    
    # calculate p_values
    X_OLS = X.copy()
    X_OLS['Intercept'] = 1.
    mod = sm.OLS(y,X_OLS,hasconst=True)
    fii = mod.fit()
    p_values = fii.pvalues

    intercept_row = pd.DataFrame({'driver':'Intercept', 'coefficient':regr.intercept_, 'p_value':p_values['Intercept']},index =[0]) 
    #coeff1=pd.DataFrame(zip(X.columns,regr.coef_,p_values.drop('Intercept')),columns =['driver', 'coefficient', 'p_value'])
    coeff=pd.DataFrame(zip(regr.feature_names_in_,regr.coef_,p_values.drop('Intercept')),columns =['driver', 'coefficient', 'p_value'])
    
    #append row to the dataframe
    coeff = pd.concat([intercept_row, coeff]).reset_index(drop = True)
    coeff_T = pd.pivot_table(coeff, values ='coefficient',
                         columns =['driver'], aggfunc = np.sum)
    coeff_T['model'] = model
    df_coefficients = pd.concat([df_coefficients, coeff_T], ignore_index=False)

    dict_coeffs[model] = coeff
    
for model in list_insufficient_data:    
    coeff = dict_coeffs[model]
    coeff_T = pd.pivot_table(coeff, values ='coefficient',
                         columns =['driver'], aggfunc = np.sum)
    coeff_T['model'] = model
    df_coefficients = pd.concat([df_coefficients, coeff_T], ignore_index=False)
    
df_mape_all = pd.merge(df_holdout_mape,
                   df_fit_mape,
                   how='inner',
                   on='model')

df_coefficients = df_coefficients.reindex(sorted(df_coefficients.columns), axis=1)
df_coefficients_all = pd.merge(df_coefficients,
                   df_mape_all,
                   how='left',
                   on='model')

df_coefficients_all = df_coefficients_all.set_index('model')
df_coefficients_all.sort_index(inplace=True)  
df_coefficients_all.fillna(0,inplace = True)  

df_coefficients_all['holdout_mape'] =  df_coefficients_all.apply(lambda x: np.nan if x.Intercept == 0 else x.holdout_mape, axis='columns')
df_coefficients_all['fit_mape'] =  df_coefficients_all.apply(lambda x: np.nan if x.Intercept == 0 else x.fit_mape, axis='columns')

