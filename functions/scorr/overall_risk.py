def normalize_kl(kl, kl_benchmark):
    """
    Normalize a k-anonymity or l-diversity value based on its benchmark value.

    Args:
        kl (int)            : The k-anonymity or l-diversity value to normalize.  Low kl = High risk, High kl = Low risk
        kl_benchmark (int)  : The benchmark to pass.

    Returns:
        float: Normalized k-anonymity or l-diversity value.     0 = Highest risk     1 = Lowest risk 
    """
    kl_min = 1

    if kl_benchmark == kl_min:
        return 1

    norm_kl = (kl - kl_min) / (2 * (kl_benchmark - kl_min))       # Normalize kl value    
    return min(1, norm_kl)                                      # Cap the normalized value at 1 if it exceeds the benchmark value

def normalize_t(t, t_benchmark):
    """
    Normalize a single t-closeness value based on a benchmark value.

    Args:
        t (float)           : The t-closeness value to normalize. Low t = Low risk, High t = High risk
        t_benchmark (float) : The benchmark t-closeness value. 

    Returns:
        float               : Normalized t-closeness value. 0 = Lowest risk, 1 = Highest risk
    """
    t_max = 1  # Assume the maximum value of t-closeness is 1. TODO: Research further
    t_min = 0 

    norm_t = 0.5 + (t - t_benchmark) / (2 * (t_max - t_min))
    norm_t = max(0, min(1, norm_t))  # Ensure the result is within [0, 1]

    return norm_t

def calculate_overall_slider_position(norm_metric:dict):
    """
    Calculate the combined conventional risk, combined extended risk and the slider position for the overall risk.

    Args:
        norm_metric (dict)           : A dictionary containing the normalized k, l, t, uq, uf, and co values.
    Returns:
        overall_slider_pos (float)   : Normalized t-closeness value     0 = Highest risk, 1 = Lowest risk 
        exten_risk (float)           : Extended risk score              0 = Lowest risk, 1 = Highest risk
        conv_risk (float)            : Conventional risk score          0 = Lowest risk, 1 = Highest risk 
    """    
    conv_risk = max(1 - norm_metric['k'], norm_metric['t'])       # l-diversity is not considered
    exten_risk = max(norm_metric['uq'], norm_metric['uf'], norm_metric['co'])

    if conv_risk > 0.5:
        overall_slider_pos = (1 - conv_risk) * 0.5
    else:
        overall_slider_pos = 0.5 + (1 - exten_risk) * 0.5
   
    return round(overall_slider_pos,2), round(exten_risk, 2), round(conv_risk, 2)