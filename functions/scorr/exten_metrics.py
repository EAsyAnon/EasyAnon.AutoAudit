import pandas as pd
import numpy as np

def combine_known_attributes(df: pd.DataFrame, known_attributes: list, remaining_attributes: list):
    """
    Generates a datframe equalent to Anonymised dataset but with combined QI values in a single column
    Args:
        df (pd.Dataframe)           : Anonymised dataset
        known_attributes (list)     : Attribute names known by the adversary
        remaining_attributes (list) : Attribute names in the calculation order other than known_attributes       

    Returns:
        pd.DataFrame                : dataset with combined QI values
    """
    combined_df = pd.DataFrame(columns=['combined_qi'])

    ## Combine known attribute values and add to the new dataset
    combined_df['combined_qi'] = df[known_attributes[0]].astype(str)
    for i in range(1, len(known_attributes)):
        combined_df['combined_qi'] += '-' + df[known_attributes[i]].astype(str)

    ## Combine remaining attribute columns to the new dataset
    remaining_columns = df[remaining_attributes]
    combined_df = combined_df.join(remaining_columns)

    ## Find auxilliary attributes

    attri_names = list(df.columns.values)               # All the attribute names of the original dataset
    columns_list = list(combined_df.columns.values)       # Attribute names of the original dataset without auxilliary attributes
    auxiliary_attributes = []
    for attribute in attri_names:
        if attribute not in known_attributes + remaining_attributes:
            auxiliary_attributes.append(attribute)

    ## Combine auxilliary attribute columns to the new dataset
    combined_df = combined_df.join(df[auxiliary_attributes])

    return combined_df, columns_list
def calc_uniqueness_risk_parameters(df: pd.DataFrame, selected_attribute: str):
    """
    Calculate uniqueness risk for each record.    
        Minimum risk = 0 ---> Record cannot be re-identified
        Maximum risk = 1 ---> Record is re-identified

    Args:
        df (pd.DataFrame)           : Anonymised dataset
        selected_attribute (str)    : Attribute name selected as a Quasi-Identifier
                                      Note : In scorr_cal.py, this function is called only once for the 'combined_qi' as the selected_attribute
    Returns:    
        r_uq_series (pd.Series)     : Uniqueness risk for each record of the dataset 
        occurrences (pd.Series)     : No of occurrences of the 'selected_attribute' values in the dataset
    """
    occurrences = df[selected_attribute].map(df[selected_attribute].value_counts())     # Compute occurrences of each attribute value

    no_records = len(df)
    log_no_records = np.log2(no_records)                        # Compute log base 2 of total records (avoiding repeated computation)
    
    r_uq_series = 1 - np.log2(occurrences) / log_no_records     # Calculate uniqueness risk as a vectorized operation

    return r_uq_series, occurrences


def calc_uniformity_risk_parameters(df: pd.DataFrame, selected_attribute: str):
    """
    Calculate uniformity risk for each record.    
        Minimum risk = 0 ---> Record cannot be re-identified
        Maximum risk = 1 ---> Record is re-identified

    Args:       
        df (pd.DataFrame)           : Anonymised dataset
        selected_attribute (str)    : Attribute name selected as a Quasi-Identifier
                                         
    Returns:    
        r_uf_series (pd.Series)     : Uniformity risk for each record of the dataset 
    """
    # Precompute counts for (selected_attribute, userID) and selected_attribute
    attr_user_counts = df.groupby([selected_attribute, 'userID']).size()
    attr_counts = df[selected_attribute].value_counts()

    # Map these counts back to the original DataFrame
    attr_user_mapping = attr_user_counts / attr_counts
    attr_user_mapping = attr_user_mapping.to_dict()

    # Compute uniformity risk for each row
    def calc_uniformity_risk(index):
        attri_val = df.loc[index, selected_attribute]
        user_id = df.loc[index, 'userID']
        return attr_user_mapping.get((attri_val, user_id), 0)

    r_uf_series = pd.Series(df.index.map(calc_uniformity_risk), dtype='float64')

    return r_uf_series

def calc_correlation_risk_parameters(df: pd.DataFrame, attri1: str, attri2: str):
    """
    Calculate correlation risk between two attribute values for each record.    
        Minimum risk = 0 ---> Record cannot be re-identified
        Maximum risk = 1 ---> Record is re-identified

    Args:       
        df (pd.DataFrame)           : Anonymised dataset
        attri1 (str)                : Column name of the first attribute (A quasi-identifier)
        attri2 (str)                : Column name of the second attribute (A sensitive attribute)      
    Returns:    
        r_co_series (pd.Series)     : Correlation risk for each record of the dataset 
    """
    # Precompute counts for attri1 (n1) and (attri1, attri2) pairs (n2)
    n1_counts = df[attri1].value_counts()
    n2_counts = df.groupby([attri1, attri2]).size()

    # Create a mapping for transition probabilities
    transition_probs = (n2_counts / n1_counts).to_dict()

    # Compute correlation-only risk for each row
    r_co_series = df.apply(
        lambda row: transition_probs.get((row[attri1], row[attri2]), 0),
        axis=1
    )

    return r_co_series



















    













    

