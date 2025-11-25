import pandas as pd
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
