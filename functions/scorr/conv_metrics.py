import pandas as pd
from typing import List
import numpy as np
import matplotlib.pyplot as plt
from collections import Counter

def calculate_k_anonymity(df: pd.DataFrame, qa_indices: List[int]) -> int:
    """
    Calculates the k-anonymity of a dataset based on its quasi-identifiers (QI).

    Parameters
    -----------
    df : pandas DataFrame
        The input DataFrame containing the dataset.
    qa_indices : list of int
        A list of the indices of the QI columns in the DataFrame.

    Returns
    -----------
    k, k_max, k_mean
        k: The minimum group size across all equivalence classes (EC).
        k_max: The maximum group size across all equivalence classes.
        k_mean: Weighted mean of group sizes 
                = sum (# records of EC x k for the EC) / # records of the dataset
                = sum of squares of group counts / sum of group counts)
    """

    # Group the DataFrame by the quasi-identifiers
    groupby_cols = df.columns[qa_indices].tolist()
    groupby_obj = df.groupby(groupby_cols)

    # Count number of records in each group
    group_counts = groupby_obj.size().reset_index(name='count')
    print('Group counts : ')
    print(group_counts)
    print('Group counts ends : ')

    k = group_counts['count'].min()        # k in k-anonymity
    k_max = group_counts['count'].max()

    # Calculate k_mean as weighted average
    group_counts_squared = (group_counts['count'] ** 2).sum()
    group_counts_sum = group_counts['count'].sum()
    k_mean = group_counts_squared / group_counts_sum

    return k, k_max, round(k_mean, 3)


def calculate_l_diversity(df: pd.DataFrame, qa_indices: List[int], sa_index: int) -> int:
    """
    Calculates the distinct l-diversity of a dataset based on its quasi-identifiers (QI) and a single sensitive attribute (SA).

    Parameters
    -----------
    df : pandas DataFrame
        The input DataFrame containing both the QI and SA columns.
    qa_indices : list of int
        A list of the indices of the QI columns in the DataFrame.
    sa_index : int
        The index of the sensitive attribute column in the DataFrame.

    Returns
    -----------
    l, l_max, l_mean
        l: The minimum number of distinct values of the sensitive attribute across all equivalence classes.
        l_max: The maximum number of distinct values of the sensitive attribute.
        l_mean: Weighted mean of l-diversity values, using group sizes as weights.
    """

    # Group the DataFrame by the quasi-identifiers
    groupby_cols = df.columns[qa_indices].tolist()
    groupby_obj = df.groupby(groupby_cols)

    # Count the number of records in each group
    group_counts = groupby_obj.size().reset_index(name='group_count')

    # Calculate distinct values of the sensitive attribute in each group
    sa_column = df.columns[sa_index]
    distinct_values = groupby_obj[sa_column].nunique().reset_index(name='distinct_count')

    # Merge distinct_values with group counts
    merged = pd.merge(distinct_values, group_counts, on=groupby_cols)

    # Calculate l (minimum distinct value) and l_max (maximum distinct value)
    l = merged['distinct_count'].min()
    l_max = merged['distinct_count'].max()

    # Calculate weighted l_mean
    weighted_sum = (merged['distinct_count'] * merged['group_count']).sum()
    total_weight = merged['group_count'].sum()
    l_mean = weighted_sum / total_weight

    return l, l_max, round(l_mean,3)



def get_groups(df: pd.DataFrame, qa_indices: List[int]) -> List[pd.DataFrame]:
    """
    Extracts groups (equivalence classes) from a DataFrame based on some quasi-identifying factors.

    Parameters
    -----------
    df : pandas.DataFrame
        The DataFrame to extract equivalence classes from.
    qa_indices : list of int
        A list of column names to group by.

    Returns
    -----------
    groups
        list of pandas.DataFrame: A list of new DataFrame including disjunct groups.
    """

    # Group the DataFrame by the quasi identifiers
    groupby_cols = df.columns[qa_indices].tolist()
    grouped = df.groupby(groupby_cols)

    # Get the list of equivalence classes as DataFrames
    groups = [group for _, group in grouped]

    return groups

def get_group_lengths(groups: List) -> List:
    return [len(group) for group in groups]

def calculate_sensitive_attr_prob_dist(df: pd.DataFrame, sa_index: int):
    """
    Calculates the probability distribution of the sensitive attribute in a dataset.

    Parameters
    -----------
    df : pandas.DataFrame
        The dataset containing the sensitive attribute.
    sa_indices : list of int
        A list of the indices of the SA columns in the DataFrame.

    Returns
    -----------
    dist
        A tuple containing the probability distributions of the
        sensitive attribute in the dataset, respectively.
    """

    dist = df.iloc[:, sa_index].value_counts(normalize=True)
    return dist

# see https://www.cs.purdue.edu/homes/ninghui/papers/t_closeness_icde07.pdf, S.6
def emd_numerical(dist_0: pd.Series, dist_1: pd.Series) -> float:
    """
    Calculates the (ordered) earth mover distance (emd) between two probability distributions when the attribute value
    is numerical.

    Parameters
    -----------
    dist_0 : pandas.Series
        A probability distribution represented as a pandas Series. The index should correspond to attribute values.
    dist_1 : pandas.Series
        Another probability distribution represented as a pandas Series. The index should correspond to attribute values.

    Returns
    -----------
    emd
        The earth mover distance between the two input distributions.
    """
    m = dist_0.size  # number of attribute values

    # convert tuple/list of numbers to their mean value
    dist_0.index = dist_0.index.map(lambda x: np.mean(x))
    dist_1.index = dist_1.index.map(lambda x: np.mean(x))

    P = dist_0.sort_index().array
    Q = dist_1.sort_index().array
    R = P - Q

    if m > 1:
        emd = (1 / (m-1)) * sum([abs(sum(R[:(i+1)])) for i in range(m)])
    else:
        emd = 0

    return emd

# see https://www.cs.purdue.edu/homes/ninghui/papers/t_closeness_icde07.pdf, S.6
def emd_categorical(dist_0: pd.Series, dist_1: pd.Series) -> float:
    """
    Calculates the equal earth mover distance (emd) between two probability distributions when the attribute value
    is categorical.

    Parameters
    -----------
    dist_0 : pandas.Series
        A probability distribution represented as a pandas Series. The index should correspond to attribute values.
    dist_1 : pandas.Series
        Another probability distribution represented as a pandas Series. The index should correspond to attribute values.

    Returns
    -----------
    emd
        The earth mover distance between the two input distributions.
    """
    # Convert indices to
    dist_0.index = dist_0.index.astype(str)
    dist_1.index = dist_1.index.astype(str)


    P = dist_0.sort_index().array
    Q = dist_1.sort_index().array

    R = P - Q

    emd = 0.5 * sum(abs(R))

    # TODO: possible extension: hierarchical distance ...
    return emd

def calculate_t_closeness(df: pd.DataFrame, qa_indices: List[int], sa_index: int) -> dict:
    """
    Calculates the max, min, and weighted mean t-closeness values for a sensitive attribute in the dataset.
    
    Parameters
    ----------
    df : pd.DataFrame
        The input dataset.
    qa_indices : List[int]
        A list of column indices representing the quasi-identifying attributes.
    sa_index : int
        The column index of the sensitive attribute.
    
    Returns
    ----------
    Max, min, and weighted mean t-closeness values.
    """
    attr_value_type = df.iloc[:, sa_index].dtype.name
    groups = get_groups(df, qa_indices)
    group_sizes = get_group_lengths(groups)
    dist_dataset = calculate_sensitive_attr_prob_dist(df, sa_index)

    t_values = []

    # Determine the appropriate EMD function based on attribute type
    emd_function = emd_numerical if attr_value_type in ["int64", "float32", "float64", "tuple"] else emd_categorical

    # Calculate t-closeness for each group
    for group in groups:
        dist_group = calculate_sensitive_attr_prob_dist(group, sa_index)
        # Ensure the group distribution matches the dataset's index (fill missing values with 0)
        dist_group = pd.Series(data=dist_group, index=dist_dataset.index).fillna(0)
        t_value = emd_function(dist_group, dist_dataset)
        t_values.append(t_value)

    # print('t-values :  ' + str(t_values))
    # Calculate weighted mean t-closeness
    weighted_sum = sum(t * size for t, size in zip(t_values, group_sizes))
    total_size = sum(group_sizes)
    weighted_mean_t = weighted_sum / total_size

    # Calculate statistics
    max_t = max(t_values)
    min_t = min(t_values)

    return round(max_t, 3), round(min_t, 3), round(weighted_mean_t, 3)
