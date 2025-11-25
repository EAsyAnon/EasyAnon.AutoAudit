import pandas as pd
def preprocess_dataset(csv_file:pd.DataFrame, data_category:str, user_id_attribute:str ):
    """
    Preprocess the dataset for the calculation based on the data_category
        If data_category is 'event-level', rename the user_id_attribute to 'userID'
        If data_category is 'person-level', add a column named 'userID' with an unique index

    Args:       
        csv_file (pd.DataFrame)     : Anonymised dataset
        data_category (str)         : 'event-level' or 'person-level'
        user_id_attribute (str)     : If data_category is 'event-level', the user identification attribute
                                      If data_category is 'person-level', this will be empty
    Returns:    
        (pd.DataFrame)              : Anonymised dataset after preprocessing
    """
    if "userID" in csv_file.columns:
        return csv_file

    if data_category == "event-level":
        csv_file.rename(columns={user_id_attribute: "userID"}, inplace=True)        # rename the user attribute to 'userID'   

    if data_category == "person-level" or data_category == "microdata" or data_category == "micro": 
            csv_file.insert(0, 'userID', range(0, len(csv_file)))                   # add a coulmn named 'userID' with an index

    return csv_file

