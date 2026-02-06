# Kaelo Odoo 17 Employer Onboarding Module

**Odoo Community Technical Assessment: Junior Python Developer – Employer Onboarding (Staff List Automation)**

## Overview

This module implements an **Employee Onboarding** system in Odoo 17.  
It provides:

- A custom model `employee.onboarding`
- A menu item, action, and view to manage onboarding records
- A CSV import wizard `employee.onboarding.import` to bulk import employee data

Features

### 1. Model Design

Defines new fields in the model:

**`employee.onboarding`**:

| Field Name        | Field Label        | Description |
|------------------|--------------------|-------------|
| `full_name`      | Full Name          | Employee full name |
| `id_number`      | ID Number          | Unique ID number |
| `date_of_birth`  | Date of Birth      | Employee DOB |
| `employee_number`| Employee Number    | Unique employee number |
| `email`          | Email Address      | Employee email |

---

### 2. UI Elements

Includes:

- **Form view** and **Tree view**
- **Menu item** under a custom top-level menu
- **Action** to open the onboarding list

---

### 3. Import Wizard

Implements a wizard: **`employee.onboarding.import`**  
This wizard reads data from:

sample_data/staff_list.csv


#### Import Rules:

- **Required fields**:  
  - ID Number  
  - Full Name  
  - Date of Birth  

- **Date format standardization**  
  Converts DOB to **DD/MM/YYYY**

- **Duplicate checking**  
  Prevents duplicate `employee_number` entries:
  - within the CSV file
  - existing in the database

- **Valid rows only**  
  Only valid rows are imported.

---

### 4. Error Handling & Feedback

- Invalid or duplicate rows are **not imported**
- A summary of results is displayed using `UserError`
- Summary includes:
  - number of records imported
  - number of failed rows
  - detailed error messages per row

---

## Setup & Run

```bash
git clone https://github.com/reitumetsemametja/kaelo_employee_onboarding_test.git
cd kaelo_employee_onboarding_test
docker-compose up -d
---

## How to Install

1. Update app list
2. Install the module

---

## How to Run the Import

1. Go to **Employee Onboarding Menu Item**
2. Open **Import Wizard**
3. Click **Import Button**
4. The wizard reads `sample_data/staff_list.csv`
5. Results are shown in a popup

---

## Notes
- If docker compose up -d exits with a odoo database initialisation error, kindly run docker compose run --rm odoo odoo -d odoo -i base --stop-after-init && docker compose up
- The import wizard reads from a fixed file path in the module but can also select from the file system if a different upload is preferred.
- The module includes basic ACLs to restrict access.

---

## Contact

For any issues or enhancements, please contact Reitumetse Mametja - reitumetsemametja@yahoo.com.
