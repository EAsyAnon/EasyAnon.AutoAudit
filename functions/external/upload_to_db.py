import hashlib
import requests
from datetime import datetime
import os
def create_dataset_hash(csv_file, hash_function='sha256'):
    """
    Creates the hash for anonymised datases

    Args:       csv_file (pd.Dataframe): Anonymised dataset
    Returns:    str: Hexadecimal hash of the anonymised dataset

    """

    dataset_str = csv_file.to_string(index=False)       # Convert the dataset to a string
    
    hash_func = hashlib.new(hash_function)
    hash_func.update(dataset_str.encode('utf-8'))
    
    dataset_hash = hash_func.hexdigest()                # Get the hexadecimal hash
    
    return dataset_hash
def create_autoaudit_results_json(csv_file, stat_df, summary_df, overall_risk, exten_risk, conv_risk):
    """
    Creates autoaudit_results.json file to upload
    Args:
        csv_file (pd.Dataframe) : Anonymised dataset
        stat_df (pd.Dataframe)  : Summarized calculated results
        overall_risk (float)    : Overall risk for the dataset (0 : No risk , 1 : Highest risk)
        exten_risk (float)      : Risk under extended attacks for the dataset (0 : No risk , 1 : Highest risk)
        conv_risk (float)       : Risk under conventional attacks for the dataset (0 : No risk , 1 : Highest risk)

    Returns:
        dict                    : auto_audit_result
    """

    auto_audit_version = 1.1  # Add the AutoAudit version here

    # Set risk statuses based on the provided risks   
    # 'failed' is not possible because create_autoaudit_results_json() is called only if AutoAudit passes
    conventional_metrics_status = "passed" if conv_risk <= 0.5 else "failed"
    extended_metrics_status = "passed with low risk" if exten_risk <= 0.33 else "passed with medium risk" if exten_risk <= 0.66 else "failed"
    autoaudit_outcome = (
        "passed with low risk in extended metrics" if overall_risk <= 0.17 
        else "passed with medium risk in extended metrics" if exten_risk <= 0.33 
        else "failed"
    )

    # Extract the attribute names for minimum and maximum values of correlation risk from stat_df
    r_co_min_attributes = stat_df.loc['Lowest Attribute', 2].split(' <--> ', 1)
    r_co_max_attributes = stat_df.loc['Highest Attribute', 2].split(' <--> ', 1)

    attribute_level_risks = create_attribute_level_risks(stat_df=stat_df, summary_df=summary_df)

    

    # Create the dictionary structure matching the Django model fields with a nested structure
    auto_audit_result = {
        "metadata": {
            "auto_audit_version": auto_audit_version,
            "auto_audit_processing_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "anonymized_dataset_hash": create_dataset_hash(csv_file=csv_file),
        },
        "risk_overview": {
            "conventional_metrics": {
                "value": conv_risk,
                "status": conventional_metrics_status,
            },
            "extended_metrics": {
                "value": exten_risk,
                "status": extended_metrics_status,
            },
            "overall_risk": overall_risk,
            "auto_audit_outcome": autoaudit_outcome,
        },
        "results": {
            "dataset_level_risks": {
                "k_anonymity": {
                    "min": stat_df.loc['Min', 3],
                    "mean": stat_df.loc['Mean', 3],
                    "max": stat_df.loc['Max', 3],
                    "quasi_identifier_name": stat_df.loc['Lowest Attribute', 3],
                },
                "l_diversity": {
                    "min": {
                        "value": stat_df.loc['Min', 4],
                        "sensitive_attribute_name": stat_df.loc['Lowest Attribute', 4],
                    },
                    "max": {
                        "value": stat_df.loc['Max', 4],
                        "sensitive_attribute_name": stat_df.loc['Highest Attribute', 4],
                    },
                },
                "t_closeness": {
                    "min": {
                        "value": stat_df.loc['Min', 5],
                        "sensitive_attribute_name": stat_df.loc['Lowest Attribute', 5],
                    },
                    "max": {
                        "value": stat_df.loc['Max', 5],
                        "sensitive_attribute_name": stat_df.loc['Highest Attribute', 5],
                    },
                },
                "uniqueness_risk": {
                    "min": stat_df.loc['Min', 0],
                    "mean": stat_df.loc['Mean', 0],
                    "max": stat_df.loc['Max', 0],
                    "quasi_identifier_name": stat_df.loc['Lowest Attribute', 0],
                },
                "uniformity_risk": {
                    "min": {
                        "value": stat_df.loc['Min', 1],
                        "quasi_identifier_name": stat_df.loc['Lowest Attribute', 1],
                    },
                    "max": {
                        "value": stat_df.loc['Max', 1],
                        "quasi_identifier_name": stat_df.loc['Highest Attribute', 1],
                    },
                },
                "correlation_risk": {
                    "min": {
                        "value": stat_df.loc['Min', 2],
                        "quasi_identifier_name": r_co_min_attributes[0],
                        "sensitive_attribute_name": r_co_min_attributes[1],
                    },
                    "mean": stat_df.loc['Mean', 2],
                    "max": {
                        "value": stat_df.loc['Max', 2],
                        "quasi_identifier_name": r_co_max_attributes[0],
                        "sensitive_attribute_name": r_co_max_attributes[1],
                    },
                },
            },
            "attribute_level_risks": attribute_level_risks,
        },
    }

    return auto_audit_result

def create_audit_feedback_json(stat_df, summary_df, overall_risk, original_dataset_hash):
    """
    Creates audit_feedback as a dict
    Args:
        csv_file (pd.Dataframe) : Anonymised dataset
        stat_df (pd.Dataframe)  : Summarized calculated results
        overall_risk (float)    : Overall risk for the dataset (0 : No risk , 1 : Highest risk)
        exten_risk (float)      : Risk under extended attacks for the dataset (0 : No risk , 1 : Highest risk)
        conv_risk (float)       : Risk under conventional attacks for the dataset (0 : No risk , 1 : Highest risk)

    Returns:
        dict                    : audit_feedback
    """

    auto_audit_version = 1.1  # Add the AutoAudit version here
    attribute_level_risks = create_attribute_level_risks(stat_df=stat_df, summary_df=summary_df)    

    # Create the dictionary structure matching the Django model fields with a nested structure
    audit_feedback = {
        "original_dataset_hash" : original_dataset_hash,

        "auto_audit" : {
            "metadata": {
                "auto_audit_version": auto_audit_version,
                "auto_audit_processing_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            },

            "dataset_status" : "passed" if overall_risk <= 0.33 else "failed",

            "result" : attribute_level_risks
        },

        "crowd_audit" : {}  # To be filled at the CrowdAudit
    }

    return audit_feedback
def create_attribute_level_risks(stat_df, summary_df):
    """
    TODO : Update these comment
    Creates the attribute_level_risks object for the auto_audit_result.json file
    Args:
        stat_df (pd.DataFrame)  : The DataFrame containing the calculated statistics
        result_df (pd.DataFrame): The DataFrame containing the calculated results

    Returns:
        dict                    : The attribute_level_risks object
    """
    
    attribute_level_risks = {
        "whole_quasi_identifier": {},
        "quasi_identifier": {},
        "sensitive_attributes": {}
    }

    # Function to determine status and comment based on max value
    def generate_status_and_comment(max_value : float, metric_str : str):
        if max_value <= 0.33:
            status = "passed with low risk"
            comment = "0 < max " + metric_str + " <= 0.33"
        elif max_value <= 0.66:
            status = "passed with medium risk"
            comment = "0.33 < max " + metric_str + " <= 0.66"
        else:
            status = "failed"
            comment = "0.66 < max " + metric_str + " <= 1"
        
        return status, comment
    
    min_correlation_value = 1
    min_correlation_qi = None
    max_correlation_value = 0
    max_correlation_qi = None

    min_max_correlation_sa = None
    sa_uniques = 0

    # Populate the whole_quasi_identifier object
     
    for _, row in summary_df.iterrows():
        attribute_name = row["Attributes"]
        metric = row["Metric"]
        max_val = row["Max"]

        if attribute_name == "Whole QI":  # Filter for 'Whole QI' only
            metric_str = "uniqueness risk" if metric == "R_uq" else "uniformity risk" if metric == "R_uf" else "correlation risk"            
            status, comment = generate_status_and_comment(max_value = max_val, metric_str = metric_str)

            attribute_level_risks["whole_quasi_identifier"][metric] = {
                "min": row["Min"],
                "mean": row["Mean"],
                "max": max_val,
                "status": status,
                "comment": comment,
            }

        elif "<-->" in attribute_name:  # Filter for sensitive attributes
            attribute_name = attribute_name.split(" <--> ")
            quasi_identifier = attribute_name[0]
            sensitive_attribute = attribute_name[1]

            if sensitive_attribute not in attribute_level_risks["sensitive_attributes"]:
                attribute_level_risks["sensitive_attributes"][sensitive_attribute] = {
                    "sensitive_attribute": sensitive_attribute,
                    "correlation_risk": {}
                }            

            if row["Min"] < min_correlation_value:
                min_correlation_value = row["Min"]
                min_correlation_qi = quasi_identifier
            
            if row["Max"] > max_correlation_value:
                max_correlation_value = row["Max"]
                max_correlation_qi = quasi_identifier

            min_max_correlation_sa = sensitive_attribute

        elif metric == "SA_Uniques":    # Filter for sensitive attribute uniques
            sa_uniques = row["Min"]

        
        else:          # Filter for quasi-identifiers

            if attribute_name not in attribute_level_risks["quasi_identifier"]:
                attribute_level_risks["quasi_identifier"][attribute_name] = {
                    "attribute_name": attribute_name,
                    "uniqueness_risk": {},
                    "uniformity_risk": {}
                }

            #metric = row["Metric"]
            
            if metric == "R_uq":  # Uniqueness risk
                #max_val = row["Max"]
                status, comment = generate_status_and_comment(max_value = max_val, metric_str = "uniqueness risk")
                attribute_level_risks["quasi_identifier"][attribute_name]["uniqueness_risk"] = {
                    "min": row["Min"],
                    "mean": row["Mean"],
                    "max": max_val,
                    "status": status,
                    "comment": comment
                }

            elif metric == "R_uf":  # Uniformity risk
                #max_val = row["Max"]
                status, comment = generate_status_and_comment(max_value = max_val, metric_str = "uniformity risk")
                attribute_level_risks["quasi_identifier"][attribute_name]["uniformity_risk"] = {
                    "min": row["Min"],
                    "mean": row["Mean"],
                    "max": max_val,
                    "status": status,
                    "comment": comment
                }
   
    attribute_level_risks["whole_quasi_identifier"]["k-anonymity"] = {
                "min": stat_df.loc['Min', 3],
                "mean": stat_df.loc['Mean', 3],
                "max": stat_df.loc['Max', 3],
                "status": "passed" if stat_df.loc['Min', 3] > 10 else "failed",
                "comment": "min k > 10" if stat_df.loc['Min', 3] > 10 else "min k <= 10"
            }
    attribute_level_risks["whole_quasi_identifier"]["R_uf"]["mean"] = stat_df.loc['Mean', 1]     # Replace the whole QI R_uf with the mean value of the dataset
    
    status, comment = generate_status_and_comment(max_value = max_correlation_value, metric_str = "correlation risk")
    attribute_level_risks["sensitive_attributes"][min_max_correlation_sa]["correlation_risk"] = {
        "min": {
            "value": min_correlation_value,
            "quasi_identifier_name": min_correlation_qi
        },

        "max": {
            "value": max_correlation_value,
            "quasi_identifier_name": max_correlation_qi
        },
        "status": status,
        "comment": comment
    }
    
    attribute_level_risks["sensitive_attributes"][min_max_correlation_sa]["no_uniques"] = sa_uniques

    attribute_level_risks["sensitive_attributes"][min_max_correlation_sa]["l_diversity"] = {
                "min": stat_df.loc['Min', 4],
                "mean": stat_df.loc['Mean', 4],
                "max": stat_df.loc['Max', 4]
            }
    
    attribute_level_risks["sensitive_attributes"][min_max_correlation_sa]["t_closeness"] = {
                "min": stat_df.loc['Min', 5],
                "mean": stat_df.loc['Mean', 5],
                "max": stat_df.loc['Max', 5],
                "status": "passed" if stat_df.loc['Max', 5] <= 0.5 else "failed",
                "comment": "min t <= 0.5" if stat_df.loc['Max', 5] <= 0.5 else "min t > 0.5"
            }
    

    return attribute_level_risks

def post_audit(folder_path, api_url, use_case):
    """
    Send a POST request with the files from a folder to the API endpoint.

    Args:
        folder_path (str): The local folder containing the files to upload.
        audit_data (dict): The dictionary containing audit data (dataset_original_hash, status, explanation).
        api_url (str): The API URL.
        use_case (int): Determines which set of files to upload (1 or 2).

    Returns:
        str: Tracking ID if successful, None otherwise.
    """
    files = {}
    try:
        if use_case == 1:
            # Build full file paths
            meta_path = os.path.join(folder_path, 'meta.json')
            audit_result_path = os.path.join(folder_path, 'auto_audit_result.json')
            dataset_path = os.path.join(folder_path, 'dataset.csv')

            # Open and upload files
            files = {
                'meta_json': open(meta_path, 'rb'),
                'auto_audit_result': open(audit_result_path, 'rb'),
                'dataset': open(dataset_path, 'rb')
            }

        elif use_case == 2:
            # Build full file paths
            meta_path = os.path.join(folder_path, 'meta.json')
            audit_feedback_path = os.path.join(folder_path, 'audit_feedback.json')            

            # Open and upload files
            files = {
                'meta_json': open(meta_path, 'rb'),
                'auto_audit_result': open(audit_feedback_path, 'rb'),
            }

        else:
            raise ValueError("Invalid use case. Use 1 for audit files or 2 for audit feedback.")

        # Send the POST request
        response = requests.post(api_url, files=files)
        print("Status Code:", response.status_code)
        print("Response:", response.text)

        # Parse the response JSON
        response_data = response.json()
        success = response_data.get('success')
        #print(response_data)
        # Check if the upload was successful

        if success:
            tracking_id = response_data.get('data', {}).get('tracking_id')
            return f"Upload Successful, Tracking ID : {tracking_id}"
        else:
            error_message = response_data.get('errorMessage', 'Unknown error occurred')
            return f"Upload Failed, Error : {error_message}"

    except requests.RequestException as e:
        print(f"Upload Failed: {e}")
    finally:
        # Ensure files are closed after the request
        for file in files.values():
            file.close()
