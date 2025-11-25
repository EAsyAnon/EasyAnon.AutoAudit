## Analysing re-identification risk based on the calculated metrics by the scoring system

conven_metric = 0
exten_metric = 0
def get_color_conventional_metrics(k, l, t, sa_uniques):

    color_list = []
    global conven_metric

    if k > 10:
        color_list.append('green2')
    else:
        color_list.append('red')

    if l == min(k,sa_uniques):
        color_list.append('green2')
    else:
        color_list.append('red')

    if t <= 0.5:
        color_list.append('green2')
    else:
        color_list.append('red')

    if k > 10 and t <= 0.5:
        color_list.append('green2')
        conven_metric = 1
    else:
        color_list.append('red')
        conven_metric = 0

    return color_list

def get_color_extended_metrics(r_uq, r_uf, r_co):

    global exten_metric

    if r_uq > 0.66 or r_uf > 0.66  or r_co > 0.66 :
        exten_metric = 0
        return 'red'
    elif r_uq > 0.33 or r_uf > 0.33  or r_co > 0.33 :
        exten_metric = 1
        return 'orange'
    else:
        exten_metric = 2
        return 'green2'
def get_color_uqufco(score : int):
    if score <= 0.33:
        return 'green2'
    elif score <= 0.66:
        return 'orange'
    else:
        return 'red'

def risk_analysis(k, l, t, r_uq, r_uf, r_co, sa_uniques):

    color_list = get_color_conventional_metrics(k, l, t, sa_uniques)

    color_list.append(get_color_uqufco(r_uq))
    color_list.append(get_color_uqufco(r_uf))
    color_list.append(get_color_uqufco(r_co))
    color_list.append(get_color_extended_metrics(r_uq, r_uf, r_co))

    # Final Risk Overview of the dataset
    if conven_metric == 0 :
        color_list.append('red')

    else:
        if exten_metric == 0:
            color_list.append('red')
        elif exten_metric == 1:
            color_list.append('orange')
        elif exten_metric == 2:
            color_list.append('green2')

    return color_list







    
    
    
    


    


