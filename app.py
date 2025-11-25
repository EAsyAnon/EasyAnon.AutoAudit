"""
EasyAnon AutoAudit - Flask Backend Application

This module provides the Flask backend for the EasyAnon AutoAudit application,
a privacy risk assessment tool that evaluates datasets for anonymization quality.

Application Workflow:
    1. Upload dataset (CSV) and metadata (JSON)
    2. Validate and verify data-metadata alignment
    3. Configure attributes and scoring parameters
    4. Calculate privacy metrics (k-anonymity, l-diversity, t-closeness, etc.)
    5. Generate risk assessment and agreement documents
    6. Submit results to external audit API

Note: This is a single-user desktop application where Flask runs locally on the user's
machine. Global variables are used for state management, which is safe in this context.
"""

import pandas as pd
import os
import json
import shutil

from flask import Flask, jsonify, render_template, request, send_file, send_from_directory
from functions.scorr.scorr_cal import run_scorer
from functions.scorr.overall_risk import calculate_overall_slider_position, normalize_kl, normalize_t
from functions.external.handle_metajson import get_metadata
from functions.external.upload_to_db import create_autoaudit_results_json, create_audit_feedback_json, post_audit
from functions.external.preprocess_dataset import preprocess_dataset
from functions.external.generate_agreement import generate_agreement

app = Flask(__name__,
            template_folder='views',
            static_folder='assets',
            static_url_path='/assets')

# ==============================================================================
# API Routes - Version Information
# ==============================================================================

@app.route('/api/version')
def get_version():
    """
    Retrieve application version from package.json.

    Returns:
        JSON: {'version': str} - Version number (defaults to '1.0.0' on error)
    """
    try:
        with open('package.json', 'r') as f:
            package_data = json.load(f)
            return jsonify({'version': package_data.get('version', '1.0.0')})
    except Exception:
        return jsonify({'version': '1.0.0'})

# ==============================================================================
# Global Variables - Application State
# ==============================================================================

# Dataset and Metadata Storage
csv_file = pd.DataFrame()           # Uploaded anonymized dataset
json_file = {}                      # Metadata file (raw)
json_data = {}                      # Parsed metadata content
csv_filename = ''                   # Filename of uploaded dataset
json_filename = ''                  # Filename of uploaded metadata
attribute_list = []                 # List of all attributes in the dataset
extracted_metadata = {}             # Processed metadata with attribute categorization
ismeta = False                      # Flag: metadata has been uploaded
isdata = False                      # Flag: dataset has been uploaded
no_records = 0                      # Number of records in the dataset

# Data-Metadata Verification Status
# Possible values: "SUCCESS", "QI_MISSING", "SA_INVALID", "ATTRIBUTES_MISMATCH", "MISSING_DATA_OR_META"
data_meta_verification = ""

# Attribute Categorization
di_list = []                        # Direct Identifiers (e.g., name, SSN)
qi_list = []                        # Quasi-Identifiers (e.g., age, zipcode)
sa_list = []                        # Sensitive Attributes (e.g., medical conditions)
target_list = []                    # Target attributes for analysis

# Dataset Configuration
data_category = ''                  # "event-level" or "person-level"
user_id_attribute = ''              # User ID attribute for event-level data (empty for person-level)
original_dataset_hash = ''          # SHA hash of original dataset from metadata
dataset_domain = ''                 # Domain/category of the dataset (e.g., healthcare, finance)

# Audit Results and API Integration
autoaudit_results_dict = {}         # Dictionary containing auto-audit results (for passing cases)
audit_feedback_dict = {}            # Dictionary containing audit feedback (for failing cases)
tracking_number = 0                 # Tracking number returned by the audit API
autoaudit_folder_path = 'autoaudit_files'  # Directory for storing temporary audit files
# API URL from environment variable, with fallback for backward compatibility
# Set EASYANON_API_URL environment variable to configure the API endpoint
api_url = os.environ.get('EASYANON_API_URL')

# Calculation Results (populated after running privacy metrics)
personal_details = {}               # User's personal details for agreement generation
results_html_table = ''             # HTML-formatted results table for display
norm_metrics = {}                   # Normalized privacy metrics (k, l, t, uq, uf, co)
stat_lists = []                     # Statistical data formatted as lists for rendering
exten_slider_pos = 0                # Extended metrics risk position (0=high risk, 1=low risk)
overall_slider_pos = 0              # Overall risk position (0=high risk, 1=low risk)

# ==============================================================================
# Helper Functions
# ==============================================================================

def get_csv_filedata(csv_file):
    """
    Extract basic metadata from the uploaded CSV dataset.

    Updates global variables:
        - attribute_list: Column names from the dataset
        - no_records: Number of rows in the dataset

    Args:
        csv_file (pd.DataFrame): The uploaded dataset
    """
    global attribute_list, no_records
    attribute_list = list(csv_file.columns)
    no_records = len(csv_file)

def veryify_data_and_meta():
    """
    Verify compatibility between uploaded dataset and metadata.

    Checks:
        1. Both dataset and metadata are uploaded
        2. All categorized attributes exist in the dataset
        3. At least one quasi-identifier is defined
        4. Exactly one sensitive attribute is defined

    Returns:
        str: Verification status code
            - "SUCCESS": All validations passed
            - "QI_MISSING": No quasi-identifiers defined
            - "SA_INVALID": Sensitive attributes != 1 (must be exactly one)
            - "ATTRIBUTES_MISMATCH": Metadata attributes don't match dataset columns
            - "MISSING_DATA_OR_META": Dataset or metadata not uploaded

    TODO: Improve logic to handle uncategorized attributes (attributes in dataset
          but not assigned to any category: DI, QI, SA, or target)
    """
    global isdata, ismeta, csv_file, json_data, attribute_list, extracted_metadata

    if isdata and ismeta:
        di_list = extracted_metadata["identifiers"]
        qi_list = extracted_metadata["quasi_identifiers"]
        sa_list = extracted_metadata["sensitive_identifiers"]
        user_id_attribute = extracted_metadata["user_id_attribute"]

        # Build list of all attributes that should be scored based on data category
        if user_id_attribute == "":  # Person-level data
            attribute_scorer_attributes = di_list + qi_list + sa_list
        else:  # Event-level data (includes user ID attribute)
            attribute_scorer_attributes = di_list + qi_list + sa_list + [user_id_attribute]

        print("Attribute Scorer Attributes:", attribute_scorer_attributes)
        print("Attribute List:", attribute_list)

        # Check if attributes match between metadata and dataset
        if set(attribute_scorer_attributes).issubset(set(attribute_list)) or set(attribute_list).issubset(set(attribute_scorer_attributes)):
            # TODO: Improve this logic to properly handle attributes that exist in the
            # dataset but are not categorized in metadata (uncategorized attributes)

            # Validate quasi-identifiers exist
            if len(qi_list) == 0:
                return "NO_QI"
            # Validate all quasi-identifiers in meta.json present in anonimised dataset
            if set(qi_list).issubset(set(attribute_list)) == False:
                return "QI_MISSING"

            # Validate exactly one sensitive attribute
            if len(sa_list) != 1:
                return "SA_INVALID"
            
            #validate the sensitive attributes in meta.json present in anonimised dataset
            if set(sa_list).issubset(set(attribute_list)) == False:
                return "SA_MISSING"

            return "SUCCESS"
        else:
            return "ATTRIBUTES_MISMATCH"
    else:
        return "MISSING_DATA_OR_META"

def run_calculations():
    """
    Execute privacy risk calculations and generate audit results.

    This function orchestrates the entire calculation workflow:
        1. Preprocesses the dataset based on data category (event/person-level)
        2. Runs privacy scoring algorithms (k-anonymity, l-diversity, t-closeness, etc.)
        3. Normalizes metrics for comparison
        4. Calculates overall risk assessment
        5. Generates audit results (pass) or feedback (fail)

    Updates global variables with calculation results:
        - results_html_table: HTML table of first 50 records with privacy metrics
        - norm_metrics: Normalized privacy metrics dictionary
        - stat_lists: Statistical summaries for rendering
        - overall_slider_pos: Overall risk position (0=high risk, 1=low risk)
        - autoaudit_results_dict: Results JSON (if passed)
        - audit_feedback_dict: Feedback JSON (if failed)

    Privacy Metrics:
        - k: k-anonymity (minimum group size)
        - l: l-diversity (sensitive attribute diversity)
        - t: t-closeness (distribution similarity)
        - uq: Uniqueness risk
        - uf: Uniformity risk
        - co: Correlation risk

    Passing Threshold:
        - overall_slider_pos >= 0.67 (risk <= 0.33) → AutoAudit PASS
        - overall_slider_pos < 0.67 (risk > 0.33) → AutoAudit FAIL

    Returns:
        JSON: {"status": "success"}

    TODO: Consider adding pagination for results table (currently limited to 50 rows)
    """
    global personal_details, csv_file, results_html_table
    global norm_metrics, stat_lists, overall_slider_pos, exten_slider_pos
    global attribute_list, di_list, qi_list, sa_list, target_list, data_category, user_id_attribute
    global autoaudit_results_dict, audit_feedback_dict, original_dataset_hash

    # Preprocess dataset based on data category (event-level vs person-level)
    csv_file = preprocess_dataset(csv_file, data_category, user_id_attribute)

    # Calculate privacy metrics using the scorer engine
    result_df, summary_df, stat_df, sa_uniques = run_scorer(csv_file, qi_list, sa_list)
    print(stat_df)
    print(result_df)

    # Convert first 50 rows to HTML for display in UI
    # TODO: Implement pagination to show all rows if needed
    results_html_table = result_df.head(50).to_html(classes='data', header="true", index=False)

    # Extract raw metrics from statistical dataframe
    metrics = {
        'k': stat_df.loc['Min', 3],     # k-anonymity (minimum)
        'l': stat_df.loc['Min', 4],     # l-diversity (minimum)
        't': stat_df.loc['Max', 5],     # t-closeness (maximum)
        'uq': stat_df.loc['Max', 0],    # Uniqueness (maximum)
        'uf': stat_df.loc['Max', 1],    # Uniformity (maximum)
        'co': stat_df.loc['Max', 2]     # Correlation (maximum)
    }

    # Normalize metrics to 0-1 scale (0=high risk, 1=low risk)
    norm_metrics = {
        'k': normalize_kl(kl=metrics['k'], kl_benchmark=11),
        'l': normalize_kl(kl=metrics['l'], kl_benchmark=min(sa_uniques, metrics['k'])),
        't': normalize_t(t=metrics['t'], t_benchmark=0.5),
        'uq': metrics['uq'],
        'uf': metrics['uf'],
        'co': metrics['co']
    }

    # Calculate overall risk position (1 - risk = privacy quality)
    # exten_risk: Extended metrics risk, conv_risk: Conventional metrics risk
    overall_slider_pos, exten_risk, conv_risk = calculate_overall_slider_position(norm_metric=norm_metrics)

    # Generate appropriate JSON output based on pass/fail threshold
    if overall_slider_pos >= 0.67:  # PASS: Low risk (high privacy)
        autoaudit_results_dict = create_autoaudit_results_json(
            csv_file=csv_file,
            stat_df=stat_df,
            summary_df=summary_df,
            overall_risk=round(1 - overall_slider_pos, 2),
            exten_risk=exten_risk,
            conv_risk=conv_risk
        )
    else:  # FAIL: High risk (low privacy)
        audit_feedback_dict = create_audit_feedback_json(
            stat_df=stat_df,
            summary_df=summary_df,
            overall_risk=1 - overall_slider_pos,
            original_dataset_hash=original_dataset_hash
        )

    # Format statistics for frontend rendering
    stat_df.reset_index(inplace=True)
    stat_df = stat_df.drop(index=0)
    stat_lists = [row.tolist() for _, row in stat_df.iterrows()]

    return jsonify({"status": "success"})

# ==============================================================================
# Flask Routes - Main Application Pages
# ==============================================================================   

@app.route('/')
def home():
    """
    Render the home/landing page.

    Returns:
        HTML: start_page.html template
    """
    return render_template('start_page/start_page.html')

@app.route('/load')
def load():
    """
    Render the data/metadata upload page with current upload status.

    Performs data-metadata verification and displays:
        - Current uploaded filenames
        - Upload status flags (isdata, ismeta)
        - Verification status (SUCCESS, errors, etc.)

    Returns:
        HTML: load.html template with upload status
    """
    global isdata, ismeta, data_meta_verification
    data_meta_verification = veryify_data_and_meta()
    return render_template('load/load.html', csvfile_data=csv_filename, jsonfile_data=json_filename,
                          isdata=isdata, ismeta=ismeta, data_meta_verification=data_meta_verification)

@app.route('/load_csv', methods=['POST'])
def load_csv():
    """
    Handle CSV dataset file upload.

    Accepts POST request with CSV file, validates, parses, and extracts basic metadata.
    Updates global state with dataset information and performs verification against
    existing metadata (if already uploaded).

    Returns:
        HTML: load.html template with updated upload status
        str: Error message if validation fails
    """
    global csv_file, isdata, ismeta, data_meta_verification, csv_filename

    if 'file' not in request.files:
        return 'No file part'

    file = request.files['file']
    csv_filename = file.filename

    if csv_filename == '':
        return 'No selected file'

    if file:
        isdata = True
        csv_file = pd.read_csv(file)
        get_csv_filedata(csv_file)
        data_meta_verification = veryify_data_and_meta()
        return render_template('load/load.html', csvfile_data=csv_filename, jsonfile_data=json_filename,
                              isdata=isdata, ismeta=ismeta, data_meta_verification=data_meta_verification)

    return 'File uploaded successfully'

@app.route('/load_json', methods=['POST'])
def load_json():
    """
    Handle JSON metadata file upload.

    Accepts POST request with JSON metadata file, validates schema, extracts attribute
    categorization, and performs verification against existing dataset (if already uploaded).

    Expected metadata fields:
        - identifiers: Direct identifiers (DI)
        - quasi_identifiers: Quasi-identifiers (QI)
        - sensitive_identifiers: Sensitive attributes (SA)
        - data_category: "event-level" or "person-level"
        - user_id_attribute: User ID (for event-level data)
        - original_dataset_hash: Hash of original dataset
        - dataset_domain: Domain/category of dataset

    Returns:
        HTML: load.html template with updated upload status
        str: Error message if validation fails
    """
    global json_filename, json_data, ismeta, isdata, data_meta_verification, extracted_metadata

    if 'file' not in request.files:
        return 'No file part'

    file = request.files['file']
    json_filename = file.filename

    if json_filename == '':
        return 'No selected file'

    if file:
        ismeta = True
        json_data = json.load(file)
        extracted_metadata = get_metadata(json_data)
        data_meta_verification = veryify_data_and_meta()
        return render_template('load/load.html', csvfile_data=csv_filename, jsonfile_data=json_filename,
                              isdata=isdata, ismeta=ismeta, data_meta_verification=data_meta_verification)

    return 'File uploaded successfully'

@app.route('/config')
def config():
    """
    Render the configuration page with attribute categorization.

    Extracts and displays metadata for user review:
        - Attribute scoring/categorization
        - Direct identifiers (DI)
        - Quasi-identifiers (QI)
        - Sensitive attributes (SA)
        - Target attributes
        - Data category (event/person-level)
        - Dataset domain and hash

    Returns:
        HTML: config.html template with attribute scoring data
    """
    global attribute_list, json_data
    global di_list, qi_list, sa_list, target_list, data_category, user_id_attribute
    global original_dataset_hash, dataset_domain

    # Extract metadata required for AutoAudit from meta.json
    extracted_metadata = get_metadata(json_data)

    attribute_scoring = extracted_metadata["attribute_scoring"]
    di_list = extracted_metadata["identifiers"]
    qi_list = extracted_metadata["quasi_identifiers"]
    sa_list = extracted_metadata["sensitive_identifiers"]
    target_list = extracted_metadata["targets"]
    data_category = extracted_metadata["data_category"]
    user_id_attribute = extracted_metadata["user_id_attribute"]
    original_dataset_hash = extracted_metadata["original_dataset_hash"]
    dataset_domain = extracted_metadata["dataset_domain"]

    return render_template('config/config.html', data=attribute_scoring)

@app.route('/calculate')
def calculate():
    """
    Execute privacy calculations and render results page.

    Workflow:
        1. Run privacy metric calculations (k, l, t, uq, uf, co)
        2. Create autoaudit_files directory
        3. Save metadata to file
        4. If PASS (slider_pos >= 0.67):
           - Save dataset and results JSON
           - Prepare for upload in /upload_process route
        5. If FAIL (slider_pos < 0.67):
           - Save feedback JSON
           - Immediately upload feedback to API
           - Clean up temporary files
        6. Render results page with metrics and visualizations

    Returns:
        HTML: calculate.html template with:
            - results_html_table: Privacy metrics table
            - norm_metrics: Normalized metric values
            - stat_lists: Statistical summaries
            - slider_pos: Overall privacy quality position
    """
    global results_html_table, norm_metrics, stat_lists, overall_slider_pos
    global autoaudit_folder_path, api_url, tracking_number, original_dataset_hash
    global autoaudit_results_dict, audit_feedback_dict

    # Execute privacy calculations
    run_calculations()

    # Create directory for audit files
    os.makedirs(autoaudit_folder_path, exist_ok=True)
    meta_file_path = os.path.join(autoaudit_folder_path, "meta.json")
    with open(meta_file_path, 'w') as json_file:
        json.dump(json_data, json_file, indent=4)

    # PASS: Save files for later upload (user confirms in /upload_process)
    if overall_slider_pos >= 0.67:
        data_file_path = os.path.join(autoaudit_folder_path, "dataset.csv")
        auto_audit_result_file_path = os.path.join(autoaudit_folder_path, "auto_audit_result.json")

        csv_file.to_csv(data_file_path, index=False)

        with open(auto_audit_result_file_path, 'w') as json_file:
            json.dump(autoaudit_results_dict, json_file, indent=4)

    # FAIL: Immediately upload feedback to API and clean up
    else:
        audit_feedback_file_path = os.path.join(autoaudit_folder_path, "audit_feedback.json")

        with open(audit_feedback_file_path, 'w') as json_file:
            json.dump(audit_feedback_dict, json_file, indent=4)

        # Upload feedback to API (use_case=2 indicates AutoAudit failure)
        tracking_number = post_audit(autoaudit_folder_path, api_url, use_case=2)
        shutil.rmtree(autoaudit_folder_path)  # Clean up temporary files

        print("AutoAudit Failed | Upload Status:", tracking_number)

    return render_template('calculate/calculate.html', table=results_html_table, metrics=norm_metrics,
                          stat_data=stat_lists, slider_pos=overall_slider_pos)

@app.route('/personal_details')
def personal_details():
    """
    Render the personal details form for agreement generation.

    Returns:
        HTML: personal_details.html template
    """
    return render_template('personal_details/personal_details.html')

@app.route('/submit_personal-details', methods=['POST'])
def submit_form():
    """
    Handle personal details form submission.

    Accepts JSON data with user's personal information required for generating
    the privacy agreement document.

    Expected JSON fields:
        - name: User's full name
        - organization: Organization name
        - email: Contact email
        - Additional fields as required by agreement template

    Returns:
        JSON: {"status": "success", "data": personal_details} on success
        JSON: {"error": "Unsupported Media Type"} with 415 status on non-JSON request
    """
    global personal_details
    if request.is_json:
        personal_details = request.get_json()
        print("Data received:", personal_details)

        return jsonify({"status": "success", "data": personal_details})
    else:
        return jsonify({"error": "Unsupported Media Type"}), 415

@app.route('/generate_agreement', methods=['GET'])
def generate_agreement_route():
    """
    Generate and download PDF privacy agreement document.

    Creates a timestamped PDF agreement using the submitted personal details
    and the agreement template. Works in both development and packaged environments
    by using absolute paths.

    File Naming:
        Format: agreement_YYYYMMDD_HHMMSS.pdf
        Example: agreement_20240315_143022.pdf

    Returns:
        File: PDF agreement document as attachment
        JSON: {"error": str} with 500 status on generation failure
    """
    global personal_details

    # Create absolute path for agreement folder (works in dev and packaged environments)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    agreement_dir = os.path.join(base_dir, 'agreement')

    # Ensure the agreement directory exists
    os.makedirs(agreement_dir, exist_ok=True)

    # Generate timestamped filename
    timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(agreement_dir, f'agreement_{timestamp}.pdf')

    try:
        print("Personal details:", personal_details)
        print("Output path:", output_path)
        generate_agreement(personal_details, output_path)

        # Extract filename for download
        filename = os.path.basename(output_path)
        return send_file(output_path, as_attachment=True, download_name=filename)
    except Exception as e:
        print(f"Error generating agreement: {e}")
        return jsonify({"error": str(e)}), 500

# ==============================================================================
# Flask Routes - Upload and Submission Flow
# ==============================================================================

@app.route('/upload_confirmation')
def upload_confirmation():
    """
    Render the upload confirmation page with risk indicator.

    Displays traffic light indicator (ampel_color) based on overall privacy score:
        - Green (1): overall_slider_pos >= 0.8333 (very low risk)
        - Yellow (0): overall_slider_pos < 0.8333 (moderate risk)

    Note: This page is only shown for passing datasets (slider_pos >= 0.67).
    Failing datasets skip directly to feedback submission.

    Returns:
        HTML: upload_confirmation.html template with:
            - ampel_color: Traffic light indicator (0=yellow, 1=green)
            - dataset_domain: Domain/category of the dataset
    """
    global exten_slider_pos, dataset_domain

    print("Dataset Domain:", dataset_domain)

    # Determine traffic light color based on privacy quality
    if overall_slider_pos >= 0.8333:
        ampel_color = 1  # Green: Very low risk
    else:
        ampel_color = 0  # Yellow: Moderate risk (but still passing)

    return render_template('upload_confirmation/upload_confirmation.html', ampel_color=ampel_color, dataset_domain=dataset_domain)

@app.route('/submit_upload', methods=['POST'])
def submit_checkbox():
    """
    Handle upload confirmation checkbox submission.

    User confirms they want to upload the anonymized dataset to the audit API.

    Returns:
        HTML: upload_progress.html template (upload in progress page)
    """
    return render_template('upload_progress/upload_progress.html')

@app.route('/upload_process')
def upload_process():
    """
    Upload passing audit results to the external API.

    Sends the following files to the audit API:
        - auto_audit_result.json: Privacy metrics and results
        - meta.json: Original metadata
        - dataset.csv: Anonymized dataset

    Use Case: 1 (AutoAudit PASS)

    After successful upload, cleans up temporary autoaudit_files directory.

    Returns:
        HTML: upload_progress.html template (shows upload status)
    """
    global tracking_number, original_dataset_hash, autoaudit_folder_path, api_url

    # Upload audit results to API (use_case=1 indicates AutoAudit pass)
    tracking_number = post_audit(autoaudit_folder_path, api_url, use_case=1)
    shutil.rmtree(autoaudit_folder_path)  # Clean up temporary files after upload

    return render_template('upload_progress/upload_progress.html')

@app.route('/upload_complete')
def upload_complete():
    """
    Render upload completion page with tracking number.

    Displays the tracking number returned by the API for reference.

    Returns:
        HTML: upload_complete.html template with tracking number
    """
    return render_template('upload_complete/upload_complete.html', tracking_num=tracking_number)

# ==============================================================================
# Flask Routes - Static Information Pages
# ==============================================================================

@app.route('/help')
def help():
    """
    Render the help/documentation page.

    Returns:
        HTML: help.html template
    """
    return render_template('help/help.html')

@app.route('/imprint')
def imprint():
    """
    Render the imprint/legal information page.

    Returns:
        HTML: imprint.html template
    """
    return render_template('imprint/imprint.html')

@app.route('/privacy')
def privacy():
    """
    Render the privacy policy page.

    Returns:
        HTML: privacy_policy.html template
    """
    return render_template('privacy_policy/privacy_policy.html')

# ==============================================================================
# Flask Routes - Serve CSS/JS from Views Folders
# ==============================================================================

@app.route('/views/<path:filename>')
def serve_view_static(filename):
    """
    Serve static files (CSS/JS) from the views folder structure.

    This allows component-based organization where each view folder contains
    its own HTML, CSS, and JS files.

    Args:
        filename: Path to the static file (e.g., 'start_page/start_page.css')

    Returns:
        File: The requested static file
    """
    return send_from_directory('views', filename)

# ==============================================================================
# Application Entry Point
# ==============================================================================

if __name__ == '__main__':
    # Development server (port 5000)
    # Production uses Waitress WSGI server on port 8000 via wsgi.py
    app.run(port=5000)






