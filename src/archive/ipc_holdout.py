# -*- coding: utf-8 -*-
"""
Created on Mon Sep 28 10:54:39 2020

@author: CASSD007

This program create train and test sets for model comparison.

"""

np.random.seed(1)
holdout_percent = 0.2

dict_holdout = {}
for model in models:
    df = dict_drivers[model].copy()
    test_count = 0
    train_count = 0
    # metrics won't calculate if fewer than 2 test observations
    while (test_count < 2) | (train_count < 2):
        df['X'] = np.random.uniform(0,1,df.shape[0])   
        df['ROLE'] =  df.apply(lambda x: 'TRAIN' if x.X > holdout_percent else 'TEST', axis='columns')
        test_count = df[df['ROLE'] == 'TEST'].shape[0]
        train_count = df[df['ROLE'] == 'TRAIN'].shape[0]
        
    dict_holdout[model] = df
    