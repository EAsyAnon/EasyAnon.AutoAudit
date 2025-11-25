"""
Test script for scorr_cal.py privacy scoring functionality
Tests the run_scorer function with various datasets to evaluate privacy metrics
"""

import pandas as pd
import sys
import os

## Add parent directory to path to enable imports from functions.scorr and functions.external modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from functions.scorr.scorr_cal import run_scorer
from functions.external.preprocess_dataset import preprocess_dataset


## TEST DATASET CONFIGURATIONS

## Test Data - Medical Insurance Dataset
csv_file = pd.read_csv("assets/dataset/anonymized_medical_insurance_v2.csv")
di_list = ['userID']                            # Direct identifier (will be added by preprocessing)
qi_list = ['age', 'sex', 'region']              # Quasi-identifiers: demographic attributes
sa_list = ['charges']                           # Sensitive attribute: medical charges


## GLOBAL VARIABLES

json_file = {}                                  # Metadata in JSON format (not used in this test)
csv_filename = ''                               # CSV file name
json_filename = ''                              # JSON metadata file name
attribute_list = []                             # List of all attributes in the dataset
no_records = 0                                  # Total number of records in the dataset


## HELPER FUNCTIONS

def get_csv_filedata(csv_file):
    """
    Extract basic information from the CSV file

    Args:
        csv_file (pd.DataFrame): Dataset to analyze

    Returns:
        None (updates global variables attribute_list and no_records)
    """
    global attribute_list
    global no_records

    attribute_list = list(csv_file.columns)     # Extract column names
    print('Attributes in dataset:', attribute_list)
    no_records = len(csv_file)                  # Count total records
    print('Number of records:', no_records)


## MAIN EXECUTION

## Display dataset information before preprocessing
get_csv_filedata(csv_file)

## Preprocess the dataset to add userID column for microdata category
csv_file = preprocess_dataset(
    csv_file,
    data_category="microdata",                  # Data category determines userID handling
    user_id_attribute=""                        # Empty string means auto-generate userID
)

## Run privacy scorer to calculate all metrics
result_df, summary_df, stat_df, sa_uniques = run_scorer(csv_file, qi_list, sa_list)

## Display results
print('\n' + '='*80)
print('PRIVACY SCORING RESULTS')
print('='*80)

print('\nSummary Dataframe (Aggregated Metrics):')
print(summary_df)

print('\nStat Dataframe (Statistical Information):')
print(stat_df)

print('\nResult Dataframe (Per-Record Risk Scores):')
print(result_df.head(20))                       # Display first 20 records only
print(f'\n... ({len(result_df)} total records)')

print('\nSensitive Attribute Unique Values:', sa_uniques)



