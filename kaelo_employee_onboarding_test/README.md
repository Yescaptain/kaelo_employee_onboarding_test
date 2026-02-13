# Kaelo Odoo 17 Employer Onboarding Test

**Odoo Community Technical Assessment: Junior Python Developer – Employer Onboarding (Staff List Automation)**

## Solution Overview

This solution implements a complete employee onboarding module for Odoo 17 with:

- **Model Design**: `employee.onboarding` model with all required fields
- **Views**: Tree view, form view, and search view for employee records
- **Import Wizard**: CSV import with comprehensive validation
- **Error Handling**: Detailed feedback on import results

## Features Implemented

### 1. Employee Onboarding Model
- `full_name` (Char): Full Name - required
- `id_number` (Char): ID Number - required
- `date_of_birth` (Date): Date of Birth - required
- `employee_number` (Char): Employee Number - required, unique constraint
- `email` (Char): Email Address

### 2. Import Wizard Validations
The wizard validates CSV data with the following rules:
- ✅ **Full Name**: Must not be empty
- ✅ **ID Number**: Must not be empty
- ✅ **Date of Birth**: Must not be empty, must be in DD/MM/YYYY format, must not be in the future
- ✅ **Employee Number**: Must be unique (no duplicates in database or within import file)

### 3. Error Handling
- Invalid rows are skipped and logged
- Detailed error messages identify which rows failed and why
- Console logging for debugging
- UserError popup shows summary and all errors
- Successful imports show notification and redirect to employee list

## Scenario

You will work on an Odoo 17 Community instance (via Docker Compose). A minimal repository is provided for you to fork.

## Test Requirements

1. **Model Design**  
   Create an Odoo model `employee.onboarding` with fields:
   - `full_name`: Full Name
   - `id_number`: ID Number
   - `date_of_birth`: Date of Birth
   - `employee_number`: Employee Number
   - `email`: Email Address
 
   Create a view,action,menu item for this model

2. **Import Function**  
   Implement a wizard (`employee.onboarding.import`) that reads `sample_data/staff_list.csv`:
   - Validate that **ID Number**, **Full Name**, and **Date of Birth** are not empty.
   - Standardise `date_of_birth` format (DD/MM/YYYY).
   - Check for duplicate `employee_number` entries.
   - For valid rows, create `employee.onboarding` records.

3. **Error Handling & Feedback**  
   - Invalid or duplicate rows should **not** be imported.
   - Output a summary of successes and failures (console log or via `UserError`).

4. **Git & Submission**  
   - Fork this repo.
   - Create a branch named `import-<your_initials>`.
   - Commit logically and push your changes.
   - Open a PR against `main` within 1 hour, with a README update on how to run your solution.

## Setup & Run

```bash
# Clone the repository
git clone <your-fork-url>
cd kaelo_employee_onboarding_test

# Start the PostgreSQL database container first
docker-compose up -d db

# Wait a few seconds for PostgreSQL to be ready
sleep 5

# Initialize the Odoo database with base module
docker-compose run --rm odoo odoo -i base -d test --db_host=db --db_user=odoo --db_password=odoo --stop-after-init

# Start all containers normally
docker-compose up -d

# Wait for Odoo to fully start (about 30 seconds)
# In a browser, go to http://localhost:8069

# Login credentials:
# - Email: admin
# - Password: admin

# Install the module:
# 1. Go to Apps menu
# 2. Click "Update Apps List" if prompted, or go to Settings > Developer Mode first
# 3. Remove 'Apps' filter from search bar
# 4. Search for "Kaelo Employee Onboarding"
# 5. Click Install

# Test the import:
# 1. Navigate to Kaelo Onboarding > Import Staff
# 2. Upload the sample_data/staff_list.csv file
# 3. Click Import

# Expected result:
# - 2 records successfully imported (John Doe, Jane Smith)
# - 4 records rejected with detailed error messages:
#   - Row 4: missing full_name
#   - Row 5: missing id_number  
#   - Row 6: future date of birth
#   - Row 7: duplicate employee_number (EMP001)

# To view logs:
docker-compose logs -f odoo

# To stop:
docker-compose down

# To stop and remove database (fresh start):
docker-compose down -v
```

## Sample CSV (`sample_data/staff_list.csv`)

```csv
full_name,id_number,date_of_birth,employee_number,email
John Doe,8001015009087,01/01/1980,EMP001,john.doe@example.com
Jane Smith,9002026009088,02/02/1990,EMP002,jane.smith@example.com
,9003037009089,03/03/1990,EMP003,missing.name@example.com    # ❌ missing full_name
Bob Brown,,04/04/1985,EMP004,bob.brown@example.com           # ❌ missing id_number
Alice Green,9105058009081,05/05/3000,EMP005,alice.green@example.com  # ❌ future DOB
Tom Tailor,9206069009082,06/06/1992,EMP001,tom.tailor@example.com    # ❌ duplicate employee_number
```

## Project Structure

```
kaelo_employee_onboarding/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── employee_onboarding.py      # Main model definition
├── wizard/
│   ├── __init__.py
│   └── staff_import_wizard.py      # Import wizard with validations
├── views/
│   └── employee_onboarding_views.xml  # All views, actions, menus
├── security/
│   └── ir.model.access.csv         # Access rights
└── tests/
    └── test_import.py              # Unit tests (optional)
```

## Evaluation Criteria

| Criterion           | Expectation                                          |
|---------------------|------------------------------------------------------|
| Correctness         | Only valid rows imported; duplicates/errors handled. |
| Code Quality        | Clear, modular Python and Odoo conventions.          |
| Error Handling      | Informative feedback; no unhandled exceptions.       |
| Git Workflow        | Clean commits; descriptive PR.                       |

---

**Contact**  
Kaelo Risk (Pty) Ltd  
2nd Floor, The Oval - East Wing, Wanderers Office Park, 52 Corlett Drive, Illovo, 2196  
Tel: 011 759 9600 | Email: service@kaelo.co.za | Web: www.kaelo.co.za
