# Contributing to EAsyAnon AutoAudit

Thank you for your interest in contributing to EAsyAnon AutoAudit! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)
- [Project Structure](#project-structure)

---

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for all contributors. Please be considerate and constructive in your communications.

---

## Getting Started

Before contributing, please:

1. **Familiarize yourself** with the project by reading the [README.md](README.md) and [User Manual](docs/USER_MANUAL.pdf)
2. **Check existing issues** to see if your contribution or bug report already exists
3. **Review open pull requests** to avoid duplicate work
4. **Understand the architecture** described in the README to know where your changes fit

---

## Development Setup

### Prerequisites

Ensure you have the following installed:
- **Node.js** (version 14 or higher) and **npm**
- **Python** (version 3.7 or higher)
- **pip** and `venv` for Python virtual environments
- **Git** for version control

### Initial Setup

1. **Fork the repository** and clone your fork:
   ```bash
   git clone https://github.com/your-username/easyanon-autoaudit.git
   cd easyanon-autoaudit
   ```

2. **Add upstream remote** to keep your fork synced:
   ```bash
   git remote add upstream https://github.com/original-repo/easyanon-autoaudit.git
   ```

3. **Set up Python environment**:
   ```bash
   python -m venv venv

   # On Windows
   .\venv\Scripts\activate

   # On macOS/Linux
   source venv/bin/activate

   pip install -r requirements/development.txt
   ```

4. **Install Node.js dependencies**:
   ```bash
   npm install
   ```

5. **Verify installation** by running the application:
   ```bash
   # Terminal 1: Start Flask backend
   python app.py

   # Terminal 2: Start Electron frontend
   npm start
   ```

### Keeping Your Fork Updated

```bash
git fetch upstream
git checkout main
git merge upstream/main
```

---

## How to Contribute

### Types of Contributions

We welcome various types of contributions:

- **Bug fixes**: Fix issues reported in the issue tracker
- **Feature enhancements**: Add new features or improve existing ones
- **Documentation**: Improve README, code comments, or user documentation
- **Testing**: Add or improve test coverage
- **Performance improvements**: Optimize algorithms or code efficiency
- **Code refactoring**: Improve code quality and maintainability

### Contribution Workflow

1. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/issue-description
   ```

2. **Make your changes** following our [coding standards](#coding-standards)

3. **Test your changes** thoroughly using the [testing guidelines](#testing-guidelines)

4. **Commit your changes** with clear, descriptive commit messages:
   ```bash
   git add .
   git commit -m "Add feature: brief description of changes"
   ```

5. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request** following the [PR process](#pull-request-process)

---

## Coding Standards

### Python Code Style

- Follow **PEP 8** style guide
- Use **meaningful variable and function names**
- Maximum line length: **120 characters**
- Use **type hints** where appropriate
- Add **docstrings** to all functions, classes, and modules

Example:
```python
def calculate_k_anonymity(dataset: pd.DataFrame, qi_columns: list) -> int:
    """
    Calculate k-anonymity for a dataset based on quasi-identifiers.

    Args:
        dataset: The anonymised dataset as a DataFrame
        qi_columns: List of quasi-identifier column names

    Returns:
        The k-anonymity value (minimum equivalence class size)
    """
    # Implementation
    pass
```

### JavaScript Code Style

- Use **ES6+ syntax** where appropriate
- Use **const** and **let** instead of **var**
- Use **meaningful variable and function names**
- Add **JSDoc comments** for complex functions
- Use **semicolons** consistently

### HTML/CSS Style

- Use **semantic HTML5** elements
- Maintain **consistent indentation** (2 spaces)
- Keep CSS organized by component
- Avoid inline styles where possible

---

## Testing Guidelines

### Running Tests

```bash
# Run all Python tests
pytest

# Run specific test files
pytest functions/scorr/test_scorr_cal.py
pytest functions/scorr/test_overall_risk.py

# Run with coverage report
pytest --cov=functions/scorr --cov-report=html
```

### Writing Tests

- **Write unit tests** for all new functions and methods
- **Test edge cases** and error conditions
- Use **descriptive test names** that explain what is being tested
- Follow the **Arrange-Act-Assert** pattern

Example:
```python
def test_k_anonymity_calculation_with_valid_data():
    """Test k-anonymity calculation returns correct value for valid dataset."""
    # Arrange
    dataset = create_sample_dataset()
    qi_columns = ['age', 'gender', 'region']
    expected_k = 3

    # Act
    result = calculate_k_anonymity(dataset, qi_columns)

    # Assert
    assert result == expected_k
```

### Test Coverage

- Aim for **minimum 80% code coverage** for new code
- All bug fixes should include a **regression test**
- Test both success and failure scenarios

---

## Pull Request Process

### Before Submitting

1. **Sync with upstream** to avoid conflicts:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Run all tests** and ensure they pass:
   ```bash
   pytest
   ```

3. **Test the build** process:
   ```bash
   npm run build
   ```

4. **Update documentation** if your changes affect user-facing features

### PR Guidelines

- **Title**: Use a clear, descriptive title (e.g., "Add l-diversity calculation for sensitive attributes")
- **Description**: Provide a detailed description including:
  - What problem does this solve?
  - What changes were made?
  - How was it tested?
  - Screenshots (if UI changes)
- **Link related issues**: Reference any related issues using `#issue-number`
- **Keep PRs focused**: One feature/fix per PR when possible
- **Be responsive**: Address review comments promptly

### PR Template

```markdown
## Description
Brief description of changes

## Related Issues
Fixes #123

## Changes Made
- Change 1
- Change 2

## Testing
- [ ] Tested manually in development mode
- [ ] All unit tests pass
- [ ] Tested built application
- [ ] Tested with sample datasets

## Screenshots (if applicable)
Add screenshots here
```

### Review Process

- PRs require at least **one approval** before merging
- Address all reviewer comments
- Maintain a respectful and collaborative tone
- Be patient during the review process

---

## Issue Reporting

### Before Creating an Issue

- **Search existing issues** to avoid duplicates
- **Try to reproduce** the issue consistently
- **Check if it's already fixed** in the latest version

### Bug Reports

Include the following information:

- **Environment**: OS, Node.js version, Python version, application version
- **Steps to reproduce**: Clear, numbered steps
- **Expected behavior**: What should happen
- **Actual behavior**: What actually happens
- **Screenshots/logs**: If applicable
- **Dataset characteristics**: Size, column types (for data processing issues)

### Feature Requests

Include:

- **Use case**: Why is this feature needed?
- **Proposed solution**: How should it work?
- **Alternatives considered**: Other approaches you've thought about
- **Additional context**: Any relevant information

---

## Project Structure

Understanding the project structure will help you navigate the codebase:

```
Electron Desktop App V4/
├── app.py                      # Flask API server
├── main.js                     # Electron main process
├── wsgi.py                     # Waitress WSGI server config
├── build_python.py             # PyInstaller build script
├── package.json                # Node.js dependencies and version
├── requirements/               # Python dependencies
│   └── development.txt        # Development dependencies
├── views/                      # HTML templates organized by page
│   ├── start_page/            # Start page (HTML, CSS, JS)
│   ├── load/                  # Load page (HTML, CSS, JS)
│   ├── calculate/             # Calculate page (HTML, CSS, JS)
│   ├── upload_confirmation/   # Upload confirmation page (HTML, CSS, JS)
│   ├── upload_progress/       # Upload progress page (HTML, CSS, JS)
│   ├── upload_complete/       # Upload complete page (HTML, CSS, JS)
│   ├── personal_details/      # Personal details page (HTML, CSS, JS)
│   ├── config/                # Configuration page (HTML, CSS, JS)
│   ├── help/                  # Help page (HTML, CSS, JS)
│   ├── imprint/               # Imprint page (HTML, CSS, JS)
│   └── privacy_policy/        # Privacy policy page (HTML, CSS, JS)
├── assets/                     # Static assets
│   ├── dataset/               # Sample datasets
│   ├── fonts/                 # Local font files
│   ├── img/                   # Images and icons
│   ├── version-loader.js      # Version management utility
│   ├── navigator.js           # Navigation utility
│   └── renderer.js            # Renderer process utility
├── functions/                  # Core Python modules
│   ├── scorr/                 # Privacy scoring engine (SCORR)
│   │   ├── scorr_cal.py      # Main scoring coordinator
│   │   ├── conv_metrics.py   # k-anonymity, l-diversity, t-closeness
│   │   ├── exten_metrics.py  # Extended privacy metrics
│   │   ├── overall_risk.py   # Risk score calculation
│   │   ├── risk_analysis.py  # Risk categorization
│   │   └── combine_qi.py     # QI combination logic
│   └── external/              # External functions
│       ├── handle_metajson.py    # Metadata validation
│       ├── meta_json_schema.json # Metadata schema
│       ├── preprocess_dataset.py # Dataset preprocessing
│       ├── upload_to_db.py       # API integration
│       └── generate_agreement.py # PDF generation
├── agreement/                  # (Legacy) Agreement generation module
├── docs/                       # Documentation
│   └── USER_MANUAL.pdf
├── installer/                  # Installation-related files
├── autoaudit_files/            # Generated audit results
├── build/                      # Electron builder configuration
├── python-dist/                # Built Python executables
└── dist/                       # Built Electron packages
```

### Key Areas for Contributions

- **Privacy Metrics** (`functions/scorr/`): Improve or add new privacy metrics
- **UI/UX** (`views/`): Enhance user interface (each page has its own folder)
- **Data Processing** (`functions/external/`): Improve dataset handling
- **API Integration** (`app.py`, `functions/external/upload_to_db.py`): Enhance backend functionality
- **Build Process** (`build_python.py`, `electron-builder` config): Improve packaging
- **Documentation** (`docs/`): Improve user manual and documentation

---

## Development Tips

### Running in Development Mode

```bash
# Flask dev server (port 5000)
python app.py

# Electron with dev flag
npm run dev
```

### Debugging

- **Flask**: Use `print()` or Python debugger (`pdb`)
- **Electron**: Use Chrome DevTools (View → Toggle Developer Tools)
- **Python tests**: Use `pytest -v -s` for verbose output with print statements

### Common Tasks

**Add a new privacy metric:**
1. Implement the metric in `functions/scorr/` directory
2. Add tests in `functions/scorr/test_*.py`
3. Integrate into `scorr_cal.py`
4. Update documentation

**Modify the UI:**
1. Edit HTML in `views/[page_name]/` directory
2. Update CSS in the same page folder
3. Add JavaScript in the same page folder
4. Update shared assets in `assets/` if needed
5. Test in both development and production builds

**Update the API:**
1. Add/modify routes in `app.py`
2. Update frontend JavaScript to call new endpoints
3. Test with sample datasets

---

## Questions or Need Help?

If you have questions or need assistance:

1. **Check the [README.md](README.md)** and [User Manual](docs/USER_MANUAL.pdf)
2. **Search existing issues** for similar questions
3. **Create a new issue** with the "question" label
4. **Be specific** about what you're trying to accomplish

---

## License

By contributing to EAsyAnon AutoAudit, you agree that your contributions will be licensed under the [MIT License](LICENSE).

---

Thank you for contributing to EAsyAnon AutoAudit! Your efforts help improve privacy assessment tools for everyone.
