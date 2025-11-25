# EasyAnon AutoAudit

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

EasyAnon AutoAudit is a tool for assessing the privacy and re-identification risk of anonymised tabular datasets designed to facilitate a comprehensive evaluation before publication, ensuring adherence to privacy requirements. This Windows desktop application combines an Electron frontend with a Flask backend. 

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Development Setup](#development-setup)
- [Running the Application](#running-the-application)
- [Building for Production](#building-for-production)
- [Testing](#testing)
- [Sample Datasets](#sample-datasets)
- [User Manual](#user-manual)
- [Academic Context](#academic-context)
- [Architecture](#architecture)
  - [Core Components](#core-components)
  - [Key Modules](#key-modules)
  - [Data Flow](#data-flow)
  - [File Structure](#file-structure)
  - [Production Server Configuration](#production-server-configuration)
  - [API Integration](#api-integration)
- [API Usage Examples](#api-usage-examples)
- [Dynamic Versioning](#dynamic-versioning)
- [Contributing](#contributing)
- [Troubleshooting](#troubleshooting)
- [References](#references)
- [License](#license)

---

## Prerequisites

Ensure you have the following installed:
- **Node.js** (version 14 or higher) and **npm**: [Download and install](https://nodejs.org/)
- **Python** (version 3.7 or higher): [Download and install](https://www.python.org/)
- **pip** (Python package manager) and `venv` for managing Python environments

---

## Development Setup

### 1. Clone the Repository
Clone the repository and navigate to the project directory.

### 2. Set Up the Flask Backend
Create a Python virtual environment:
```bash
python -m venv venv
```

Activate the virtual environment:
- On **Windows**:
  ```bash
  .\venv\Scripts\activate
  ```
- On **macOS/Linux**:
  ```bash
  source venv/bin/activate
  ```

Install the required Python dependencies:
```bash
pip install -r requirements/development.txt
```

### 3. Set Up the Electron Frontend
Install the Node.js dependencies:
```bash
npm install
```

---

## Running the Application

### Development Mode

**Start Flask backend (development server on port 5000):**
```bash
python app.py
```
Confirm that the app runs on `http://127.0.0.1:5000`.

**Start desktop application:**
```bash
npm start
# or
npm run dev
```
This launches the Electron frontend and automatically starts the Waitress WSGI server on `http://127.0.0.1:8000` as the backend.

---

## Building for Production

**Quick Start:**
```bash
npm run build
```
**Note:** Run with administrator privileges on Windows for proper file permissions.

When you execute `npm run build`, the following automated steps occur:
1. **Prebuild Hook**: Automatically runs `npm run build-python` (defined in `package.json` as a prebuild script)
2. **Python Executable**: PyInstaller creates a standalone Python executable in `python-dist/`
3. **Electron Build**: Electron Builder packages the app with the Python executable into platform-specific installers

### 1. Build Python Executable
```bash
npm run build-python
# or directly
python build_python.py
```
This creates PyInstaller executable in `python-dist/` directory.

**Note**: Hard-coded project path in `build_python.py:10` may need updating for different environments.

### 2. Build Electron App
```bash
# Build for all platforms
npm run build

# Platform-specific builds
npm run build-win
npm run build-mac
npm run build-linux

# Package without installer
npm run pack
```

The build process:
1. `build_python.py` creates executable using PyInstaller
2. Electron builder packages the executable with the Electron app
3. Platform-specific installers are generated (NSIS for Windows, DMG for macOS, AppImage for Linux)

---

## Testing

```bash
# Run all Python tests using pytest
pytest

# Specific test files
pytest functions/scorr/test_scorr_cal.py
pytest functions/scorr/test_overall_risk.py
```

---

## Sample Datasets

The `assets/dataset/` folder contains sample original and anonymised datasets with their corresponding metadata files for testing the system. These datasets can be used to test the system.

### Available Datasets

**1. dummy_dataset**
- **Quasi-Identifiers (QI)**: gender, region, age
- **Sensitive Attributes (SA)**: final_result

**2. hospital_outpatient_data**
- **Direct Identifiers (DI)**: patient_ID
- **Quasi-Identifiers (QI)**: Visit_Date, Age, Gender, Postcode
- **Sensitive Attributes (SA)**: Diagnosis

**3. medical_insurance**
- **Quasi-Identifiers (QI)**: age, sex, children, smoker, region
- **Sensitive Attributes (SA)**: charges

Each dataset includes:
- CSV file containing the anonymised data
- JSON metadata file defining attribute classifications and dataset properties

To test the system, load any of these datasets along with their metadata through the application interface.

---

## User Manual

For detailed instructions on using the EasyAnon AutoAudit application, refer to the [USER_MANUAL.pdf](docs/USER_MANUAL.pdf). The user manual provides:
- Step-by-step guidance for using the application
- Explanation of privacy metrics and scoring
- Instructions for uploading datasets and metadata
- Report generation and interpretation
- Troubleshooting common issues

---

## Academic Context

EasyAnon implements the System for Calculating Open-data Re-identification Risk (SCORR), a comprehensive framework for evaluating re-identification risks in anonymised tabular datasets. This system addresses critical privacy challenges in open data publishing, where datasets remain vulnerable to re-identification despite anonymisation efforts.

### Background

Open data promotes transparency and innovation but introduces privacy risks. High-profile incidents—including the Cambridge Analytica scandal, Google DeepMind's patient record access, and successful de-anonymisation of the NYC Taxi dataset, Netflix movie ratings, AOL search queries, and Australian Medicare data—demonstrate that anonymised data remains vulnerable to re-identification attacks.

### SCORR Framework

SCORR provides a systematic approach to evaluate re-identification risks for both categorical and numerical data in tabular datasets. The framework distinguishes between:

- **SCORR**: The mathematical framework that calculates and analyses re-identification risks
- **AutoAudit**: The intuitive software implementation providing user-friendly access to SCORR's capabilities

### Key Features

**Comprehensive Scoring System**
SCORR combines conventional privacy metrics (k-anonymity, l-diversity, t-closeness) with novel extended metrics (uniqueness, uniformity, and correlation risks). This multi-metric approach improves recognition of re-identification risks under varying levels of adversarial knowledge.

**Risk Analysis Framework**
Beyond calculating privacy metrics, SCORR categorises datasets according to their compliance with legal regulations (via conventional metrics) and assigns low, medium, or high re-identification risk levels (via extended metrics). The system provides an overall risk assessment to support informed dataset release decisions aligned with GDPR guidance.

**Minimal User Interaction**
AutoAudit requires only basic input: dataset upload, type selection (event-level or person-level), and identification of Quasi-Identifiers (QIs) and Sensitive Attributes (SAs). The system automatically performs comprehensive privacy risk assessment, considering worst-case re-identification scenarios.

---

## Architecture

### Core Components

**Flask Backend (`app.py`)**
- Main API server running on port 8000 via Waitress WSGI server (`wsgi.py`) in production
- Routes for dataset load, metadata processing, privacy scoring, report generation, upload and etc.
- Global state management for dataset processing workflow
- Integration with an external API for audit results submission

**Electron Frontend (`main.js`)**
- Desktop application wrapper that launches and manages Flask server
- Uses Waitress for production-ready server deployment
- Handles platform-specific executable paths for packaged applications
- Server health checking and automatic startup (`main.js:16-68`)
- Comprehensive cleanup process kills Flask processes on port 8000

**Privacy Scoring Engine (`functions/scorr/`)**
- `scorr_cal.py`: Main scoring coordinator, combines all metrics
- `conv_metrics.py`: Conventional metrics (k-anonymity, l-diversity, t-closeness) calculation
- `exten_metrics.py`: Extended metrics (uniqueness, uniformity, correlation risks) calculation
- `overall_risk.py`: Risk normalization and overall score calculation (0-1 scale)
- `risk_analysis.py`: Risk categorization and analysis
- `combine_qi.py`: Combination of quasi identifiers for further analysis

### Key Modules

**External Functions (`functions/external/`)**
- `handle_metajson.py`: JSON schema validation and metadata extraction
- `meta_json_schema.json`: Schema definition for metadata validation
- `preprocess_dataset.py`: Dataset preprocessing and validation
- `upload_to_db.py`: Database integration and audit result submission
- `generate_agreement.py`: PDF agreement generation containing collected user details and dataset information

### Data Flow

1. **Dataset Upload**: User uploads CSV dataset and JSON metadata through Electron UI
2. **Validation**: Metadata validated against schema, dataset preprocessed
3. **Scoring**: Multiple privacy metrics calculated on quasi-identifiers and sensitive attributes
4. **Risk Assessment**: Metrics normalized and combined into overall risk score
5. **API Submission**: Results optionally submitted to external audit API

### File Structure

- `views/`: HTML templates organized by page (start_page, load, calculate, upload, etc.)
- `assets/`: Static assets including fonts, images, datasets, and JavaScript utilities
  - `dataset/`: Sample anonymised datasets with metadata for testing (see [Sample Datasets](#sample-datasets))
  - `fonts/`: Local font files for offline use
  - `img/`: Application images and icons
- `functions/`: Core Python modules
  - `scorr/`: Privacy scoring engine (SCORR framework implementation)
  - `external/`: External functions (metadata processing, agreement generation, API integration)
- `agreement/`: PDF agreement generation module
- `docs/`: Documentation including user manual
- `autoaudit_files/`: Generated audit results and temporary files
- `build/`: Electron builder configuration and assets
- `installer/`: Installation-related files
- `requirements/`: Python dependency files
- `python-dist/`: Generated Python executables for packaging

### Production Server Configuration

- The production Flask server uses **Waitress WSGI server** (not Flask's dev server)
- Server runs on port **8000** (not 5000) via `wsgi.py`
- In development: `python app.py` runs Flask dev server on port 5000
- In production/packaged: Electron spawns the Waitress server process

### API Integration

- External audit API endpoint: `api_url` in `app.py`
- Two use cases: AutoAudit passed (use_case=1) vs failed (use_case=2)
- Tracking number returned for audit result reference

---

## API Usage Examples

This section provides examples for interacting with the external EasyAnon audit API that the application submits results to after completing privacy assessments.

### External Audit API

**Endpoint**: Configured via `EASYANON_API_URL` environment variable (see Configuration section above)

**Description**: External API for submitting AutoAudit results (passed datasets) or feedback (failed datasets) to the EasyAnon backend system.

**Configuration**: Defined in [app.py:93](app.py#L93)

---

### Use Cases

The application submits to this API in two scenarios:

#### Use Case 1: AutoAudit PASS (overall_slider_pos >= 0.67)

When a dataset passes the privacy assessment, the following files are submitted:
- `auto_audit_result.json` - Privacy metrics and calculated results
- `meta.json` - Original metadata with attribute categorization
- `dataset.csv` - The anonymized dataset

**Triggered by**: User confirmation in `/upload_process` route ([app.py:610-633](app.py#L610-633))

#### Use Case 2: AutoAudit FAIL (overall_slider_pos < 0.67)

When a dataset fails the privacy assessment, feedback is automatically submitted:
- `audit_feedback.json` - Privacy metrics and failure reasons

**Triggered automatically**: After calculation in `/calculate` route ([app.py:470-481](app.py#L470-481))

---

### Request Format

**Method**: `POST`

**Content-Type**: `multipart/form-data`

**Parameters**:
- `use_case` (integer):
  - `1` = AutoAudit passed (submitting approved dataset)
  - `2` = AutoAudit failed (submitting feedback only)
- `files`: Multipart file uploads (JSON and CSV files)

---

### cURL Examples

#### Example 1: Submit Passed AutoAudit Results (Use Case 1)

```bash
# Replace <API_URL> with your configured API endpoint or the default
curl -X POST \
  <API_URL> \
  -F "use_case=1" \
  -F "auto_audit_result=@autoaudit_files/auto_audit_result.json" \
  -F "meta=@autoaudit_files/meta.json" \
  -F "dataset=@autoaudit_files/dataset.csv"
```

#### Example 2: Submit Failed AutoAudit Feedback (Use Case 2)

```bash
# Replace <API_URL> with your configured API endpoint or the default
curl -X POST \
  <API_URL> \
  -F "use_case=2" \
  -F "audit_feedback=@autoaudit_files/audit_feedback.json"
```

---

### Response Format

**Success Response**:
```json
{
  "status": "success",
  "tracking_number": 123456789,
  "message": "Audit results submitted successfully"
}
```

**Error Response**:
```json
{
  "status": "error",
  "message": "Invalid file format or missing required fields"
}
```

---

### Integration Points in Application

The external API integration is handled by the `post_audit()` function in [functions/external/upload_to_db.py](functions/external/upload_to_db.py):

```python
# Use Case 1: Passed datasets (triggered by user confirmation)
tracking_number = post_audit(autoaudit_folder_path, api_url, use_case=1)

# Use Case 2: Failed datasets (triggered automatically)
tracking_number = post_audit(autoaudit_folder_path, api_url, use_case=2)
```

**Tracking Number**: The API returns a tracking number that is displayed to the user in the `/upload_complete` page ([app.py:638-648](app.py#L638-648)).

---
## Dynamic Versioning

- Version information is stored in `package.json` as the single source of truth
- Flask endpoint `/api/version` reads and serves the version from `package.json`
- `assets/version-loader.js` automatically fetches and displays version on all HTML templates
- To update version: Simply edit `"version"` field in `package.json`
- All pages automatically reflect the version change without manual template editing
- Includes error handling with fallback to "1.0.0" if `package.json` cannot be read

---

## Contributing

We welcome contributions! This project is open to improvements, bug fixes, and new features.

### Quick Development Guide

**Frontend Development:**
- Modify HTML templates in `views/` directory (organized by page)
- Update CSS and JavaScript within each view folder
- Update shared assets in `assets/` directory (fonts, images, utilities)
- Changes apply automatically if hot-reloading is enabled

**Backend Development:**
- Modify Flask API routes in `app.py`
- Update privacy scoring algorithms in `functions/scorr/` directory
- Update metadata processing and external functions in `functions/external/` directory
- Restart Flask server to apply changes

### Contribution Guidelines

For comprehensive contribution guidelines, please see [CONTRIBUTING.md](CONTRIBUTING.md), which includes:
- **Development setup**: Forking, cloning, and environment configuration
- **Coding standards**: Python (PEP 8), JavaScript (ES6+), HTML/CSS best practices
- **Testing requirements**: Unit tests, coverage expectations, and test examples
- **Pull request process**: PR templates, review process, and guidelines
- **Issue reporting**: Bug reports and feature request templates
- **Project structure**: Detailed codebase navigation guide

---

## Troubleshooting

### Port Conflicts
- **Development**: If another application is using port `5000`, stop the conflicting process or change the port in `app.py`
- **Production**: If port `8000` is in use, the Electron app will fail to start the Flask server

### Dependency Issues
Ensure all dependencies are installed correctly by re-running:
```bash
pip install -r requirements/development.txt
npm install
```

### Build Issues
- Check that `build_python.py:10` has the correct project path for your environment
- Verify that PyInstaller successfully created the executable in `python-dist/`

### Platform-Specific Issues
- **Windows**: Ensure paths use backslashes or escaped forward slashes
---

Now you're ready to develop, test, and build the EasyAnon AutoAudit application!

---

## References

[1] J. Folz, M. D. Vidanalage, R. Aufschläger, A. Almaini, M. Heigl, D. Fiala, and M. Schramm, "Scoring System for Quantifying the Privacy in Re-Identification of Tabular Datasets," *IEEE Access*, vol. 13, pp. 75727-75743, 2025, doi: [10.1109/ACCESS.2025.3563309](https://doi.org/10.1109/ACCESS.2025.3563309).

[2] M. D. Vidanalage, J. Folz, M. Heigl, S. Wilhelm, and M. Schramm, "System for Calculating Open-data Re-identification Risk (SCORR)," Zenodo, Jul. 2025, doi: [10.5281/zenodo.16740751](https://doi.org/10.5281/zenodo.16740751).

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
