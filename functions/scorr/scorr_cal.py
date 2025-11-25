from timeit import default_timer as timer
import pandas as pd
from tkinter.filedialog import askopenfile

from functions.scorr.exten_metrics import combine_known_attributes, calc_uniqueness_risk_parameters, calc_uniformity_risk_parameters, calc_correlation_risk_parameters
from functions.scorr.conv_metrics import calculate_k_anonymity, calculate_l_diversity, calculate_t_closeness

def get_max_risks(summary_df: pd.DataFrame, metric: str):
    """
    Calculate the max risk and find the attribute name corresponding to max risk value
    Args:       
        summary_df (pd.DataFrame)   : Dataset contains min, mean, max values of exted metrics calculated for each attributes
        metric (str)                : Metric name of which max risk value to be calculated      
    Returns:    
        max risk                    : Max risk value
        max risk attribute          : Attribute name corresponding to max risk value
    """
    # Filter rows where the Metric matches the specified metric
    filtered_df = summary_df[summary_df['Metric'] == metric]
    
    if filtered_df.empty:
        return None, None  # Handle case where metric doesn't exist
    
    # Find the row with the maximum value in the 'Max' column
    max_row = filtered_df.loc[filtered_df['Max'].idxmax()]
    
    # Return the maximum value and the corresponding Attributes value
    return max_row['Max'], max_row['Attributes']

def get_min_risks(summary_df: pd.DataFrame, metric: str):
    """
    Calculate the min risk and find the attribute name corresponding to min risk value
    Args:       
        summary_df (pd.DataFrame)   : Dataset contains min, mean, max values of exted metrics calculated for each attributes
        metric (str)                : Metric name of which min risk value to be calculated      
    Returns:    
        min risk                    : Min risk value
        min risk attribute          : Attribute name corresponding to min risk value
    """

    # Filter rows where the Metric matches the specified metric
    filtered_df = summary_df[summary_df['Metric'] == metric]
    
    if filtered_df.empty:
        return None, None  # Handle case where metric doesn't exist
    
    # Find the row with the minimum value in the 'Min' column
    min_row = filtered_df.loc[filtered_df['Min'].idxmin()]
    
    # Return the minimum value and the corresponding Attributes value
    return min_row['Min'], min_row['Attributes']

def get_mean_risks(summary_df : pd.DataFrame, metric : str):    
    """
    Calculate the mean risk of a metric
    Args:       
        summary_df (pd.DataFrame)   : Dataset contains min, mean, max values of exted metrics calculated for each attributes
        metric (str)                : Metric name of which mean risk value to be calculated      
    Returns:    
        max risk                    : Max risk value
    """

    mean_risk = []
    ind = summary_df.index[summary_df['Metric'] == metric].tolist()
    for i in ind:
       mean_risk.append(summary_df.loc[i]['Mean'])
    return sum(mean_risk) / len(mean_risk)

def create_stat_df(summary_df : pd.DataFrame):
    """
    Calculate the max risk and find the attribute name corresponding to max risk value
    Args:       
        summary_df (pd.DataFrame)   : Dataset contains min, mean, max values of exted metrics calculated for each attributes
        metric (str)                : Metric name of which max risk value to be calculated      
    Returns:    
        max risk                    : Max risk value
        max risk attribute          : Attribute name corresponding to max risk value
    """
    stat_df = pd.DataFrame(columns=['Metric', 'Min', 'Mean', 'Max', 'Lowest Attribute', 'Highest Attribute'])
    metrics = summary_df['Metric'].unique()
    for metric in metrics:
        max_risk, max_attribute = get_max_risks(summary_df, metric)
        min_risk, min_attribute = get_min_risks(summary_df, metric)
        stat_df.loc[len(stat_df)] = [metric, min_risk, round(get_mean_risks(summary_df, metric),3), max_risk, min_attribute, max_attribute]
    return stat_df

def run_scorer(dataset : pd.DataFrame, qi_list : list, sa_list : list):
    """
    Calculate all the conventional and extended metrics    

    Args:       
        dataset (pd.DataFrame)      : Anonymised dataset
        qi_list (list)              : List of quasi-identifieres 
        sa_list (list)              : List of sensitive attributes
       
    Returns:    
        result_df (pd.DataFrame)    : Anonymised dataset with extended metrics calculated for each record
        stat_df (pd.DataFrame)      : Summarized results with min, mean & max values
        sa_uniques (int)            : No of unique values in the selected sensitive attribute
    """

    # Check for non-empty df
    if dataset.empty:
        raise ValueError('A dataset is not loaded !')

    # Create a summary dataframe to store the summarized results
    summary_df = pd.DataFrame(columns=['Metric', 'Attributes', 'Min', 'Max', 'Mean'])
    
    no_records = dataset.shape[0]
    nan_count = dataset.isna().sum().sum()      # Count NaN values
    dataset = dataset.fillna(0)                 # Fill NaN with 0

    result_df = dataset.copy()                  # Store results of each row in a new dataframe, result_df

    # Get the indices of QIs and SAs
    qi_indices = [dataset.columns.get_loc(qi) for qi in qi_list]
    sa_indices = [dataset.columns.get_loc(sa) for sa in sa_list]    

    # Create combined df combining all QI values
    combined_df, columns_list = combine_known_attributes(df=dataset, known_attributes=qi_list, remaining_attributes=['userID'] + sa_list)

    # R-uq : Whole QI with Combined df
    uq_series, mm_occurrence  = calc_uniqueness_risk_parameters(combined_df, 'combined_qi')
    uq_results = ['R_uq', 'Whole QI', round(uq_series.min(), 3), round(uq_series.max(), 3), round(uq_series.mean(), 3)]
    summary_df.loc[len(summary_df)] = uq_results
    result_df['R-uq'] = uq_series      

    # R-uf : Whole QI
    uf_series = calc_uniformity_risk_parameters(df=combined_df, selected_attribute='combined_qi')
    uf_results = ['R_uf', 'Whole QI', round(uf_series.min(),3), round(uf_series.max(),3), round(uf_series.mean(),3)]
    summary_df.loc[len(summary_df)] = uf_results
    result_df['R-uf Whole QI'] = uf_series

    # R-uf : Single QIs
    for attri in qi_list:
        uf_series = calc_uniformity_risk_parameters(df=dataset, selected_attribute=attri)
        uf_results = ['R_uf', attri, round(uf_series.min(),3), round(uf_series.max(),3), round(uf_series.mean(),3)]
        summary_df.loc[len(summary_df)] = uf_results
        result_df['R-uf - ' + attri] = uf_series

    # R-co
    for i in range(len(qi_list)):
        for k in range(len(sa_list)):
            co_series = calc_correlation_risk_parameters(df=dataset, attri1=qi_list[i], attri2=sa_list[k])
            co_results = ['R_co', qi_list[i] + ' <--> ' + sa_list[k], round(co_series.min(),3), round(co_series.max(),3), round(co_series.mean(),3)]
            summary_df.loc[len(summary_df)] = co_results
            result_df['R-co - ' + qi_list[i] + ' <--> ' + sa_list[k]] = co_series

    stat_df = create_stat_df(summary_df)
    print("Summary DF : ")
    print(summary_df)

    # k, l & t calculation
    k, k_max, k_mean = calculate_k_anonymity(df=dataset, qa_indices=qi_indices)
    l, l_max, l_mean = calculate_l_diversity(df=dataset, qa_indices=qi_indices, sa_index=sa_indices[0])
    t, t_min, t_mean = calculate_t_closeness(df=dataset, qa_indices=qi_indices, sa_index=sa_indices[0])

    # Add k, l & t to stat_df
    stat_df.loc[len(stat_df)] = ['k-anonymity', k, k_mean, k_max, 'Whole QI', 'Whole QI']
    stat_df.loc[len(stat_df)] = ['l-diversity', l, l_mean, l_max, sa_list[0], sa_list[0]]    # For now, Lowest & Highest Attribute is the SA. TODO : Change when multiple SAs are considered.
    stat_df.loc[len(stat_df)] = ['t-closeness', t_min, t_mean, t, sa_list[0], sa_list[0]]    # For now, Lowest & Highest Attribute is the SA. TODO : Change when multiple SAs are considered.
    
    sa_uniques = dataset[sa_list[0]].unique().size
    summary_df.loc[len(summary_df)] = ['SA_Uniques', '-', sa_uniques, '-', '-']


    stat_df = stat_df.transpose()

    # Rearrange the columns to a new order
    new_column_order = [3, 4, 5, 0, 1, 2]
    stat_df = stat_df[new_column_order]
    
    return result_df, summary_df, stat_df, sa_uniques





