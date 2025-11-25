"""
Test script for overall_risk.py normalization and risk calculation functions
Tests normalize_kl, normalize_t, and calculate_overall_slider_position functions with various input values
"""

from overall_risk import normalize_kl, normalize_t, calculate_overall_slider_position

## Define test value ranges for k-anonymity, l-diversity, and t-closeness metrics
k_list = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 30, 50, 100, 200]
l_list = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
t_list = [0.01, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 2.0, 3.0, 5.0, 10.0, 20.0]

## Test normalize_kl function with k-anonymity values
norm_k_list = []

for k in k_list:
    norm_k = normalize_kl(k, 11)        # Normalize k values against benchmark of 11
    norm_k_list.append(norm_k)

print('Normalized k list : ', norm_k_list)

## Test normalize_t function with t-closeness values
norm_t_list = []

for t in t_list:
    norm_t = normalize_t(t, 0.5)        # Normalize t values against benchmark of 0.5
    norm_t_list.append(norm_t)

print('Normalized t list : ', norm_t_list)

## Test calculate_overall_slider_position function with sample metrics
metrics = {'k': 15,'l': 3, 't': 0.2, 'uq': 0.3, 'uf': 0.1, 'co': 0.2}
sa_uniques = 3                          # Number of unique values in sensitive attributes

## Normalize all metrics before calculating overall risk
norm_metrics = {
        'k': normalize_kl(kl = metrics['k'], kl_benchmark = 11),
        'l': normalize_kl(kl = metrics['l'], kl_benchmark = min(sa_uniques, metrics['k'])),
        't': normalize_t(t = metrics['t'], t_benchmark = 0.5),
        'uq': metrics['uq'],            # Uniqueness risk is already normalized (0-1)
        'uf': metrics['uf'],            # Uniformity risk is already normalized (0-1)
        'co': metrics['co']             # Correlation risk is already normalized (0-1)
    }

print('Normalized Metrics : ', norm_metrics)

## Calculate overall slider position and risk components
overall_slider_pos, exten_risk, conv_risk  = calculate_overall_slider_position(norm_metric=norm_metrics)

print('Overall slider position : ', overall_slider_pos)
print('Extended risk : ', exten_risk)
print('Conventional risk : ', conv_risk)





