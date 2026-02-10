import base64
import csv
import io
import logging
from datetime import datetime, date

from odoo import api, fields, models, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class StaffImportWizard(models.TransientModel):
    _name = 'employee.onboarding.import'
    _description = 'Import Employee Onboarding'

    csv_file = fields.Binary(string='CSV File', required=True)
    filename = fields.Char(string='Filename')

    def _parse_date(self, date_str):
        """
        Parse date from DD/MM/YYYY format.
        Returns tuple: (date_object, error_message)
        """
        if not date_str or not date_str.strip():
            return None, "Date of Birth is empty"
        
        date_str = date_str.strip()
        try:
            parsed_date = datetime.strptime(date_str, '%d/%m/%Y').date()
            return parsed_date, None
        except ValueError:
            return None, f"Invalid date format '{date_str}' (expected DD/MM/YYYY)"

    def _validate_row(self, row, row_number, existing_emp_numbers, imported_emp_numbers):
        """
        Validate a single CSV row.
        Returns tuple: (is_valid, errors_list)
        """
        errors = []
        
        # Get field values with safe access
        full_name = (row.get('full_name') or '').strip()
        id_number = (row.get('id_number') or '').strip()
        date_of_birth_str = (row.get('date_of_birth') or '').strip()
        employee_number = (row.get('employee_number') or '').strip()
        email = (row.get('email') or '').strip()

        # Validate required fields
        if not full_name:
            errors.append("Full Name is empty")
        
        if not id_number:
            errors.append("ID Number is empty")
        
        # Parse and validate date of birth
        parsed_date, date_error = self._parse_date(date_of_birth_str)
        if date_error:
            errors.append(date_error)
        elif parsed_date and parsed_date > date.today():
            errors.append(f"Date of Birth '{date_of_birth_str}' is in the future")
        
        # Check for duplicate employee_number in database
        if employee_number and employee_number in existing_emp_numbers:
            errors.append(f"Employee Number '{employee_number}' already exists in database")
        
        # Check for duplicate employee_number in current import batch
        if employee_number and employee_number in imported_emp_numbers:
            errors.append(f"Employee Number '{employee_number}' is duplicated in the import file")
        
        return len(errors) == 0, errors, {
            'full_name': full_name,
            'id_number': id_number,
            'date_of_birth': parsed_date,
            'employee_number': employee_number,
            'email': email,
        }

    def action_import(self):
        """
        Main import action - reads CSV and creates employee.onboarding records.
        """
        self.ensure_one()
        
        if not self.csv_file:
            raise UserError(_("Please upload a CSV file."))
        
        # Decode CSV data
        try:
            data = base64.b64decode(self.csv_file)
            file_content = data.decode('utf-8')
        except Exception as e:
            raise UserError(_("Error reading file: %s") % str(e))
        
        # Parse CSV
        try:
            f = io.StringIO(file_content)
            reader = csv.DictReader(f)
            rows = list(reader)
        except Exception as e:
            raise UserError(_("Error parsing CSV: %s") % str(e))
        
        if not rows:
            raise UserError(_("The CSV file is empty or has no data rows."))
        
        # Get existing employee numbers from database
        existing_records = self.env['employee.onboarding'].search([])
        existing_emp_numbers = set(existing_records.mapped('employee_number'))
        
        # Track employee numbers being imported in this batch
        imported_emp_numbers = set()
        
        # Process rows
        success_count = 0
        error_details = []
        employees_to_create = []
        
        for row_idx, row in enumerate(rows, start=2):  # Start at 2 (header is row 1)
            is_valid, errors, parsed_data = self._validate_row(
                row, row_idx, existing_emp_numbers, imported_emp_numbers
            )
            
            if is_valid:
                # Add employee number to imported set for duplicate detection
                if parsed_data['employee_number']:
                    imported_emp_numbers.add(parsed_data['employee_number'])
                employees_to_create.append(parsed_data)
            else:
                row_name = parsed_data.get('full_name') or parsed_data.get('employee_number') or f"Row {row_idx}"
                error_details.append(f"Row {row_idx} ({row_name}): {'; '.join(errors)}")
        
        # Create valid records
        EmployeeOnboarding = self.env['employee.onboarding']
        for emp_data in employees_to_create:
            try:
                EmployeeOnboarding.create(emp_data)
                success_count += 1
            except Exception as e:
                error_details.append(f"Failed to create record for {emp_data.get('full_name', 'Unknown')}: {str(e)}")
        
        # Build summary message
        summary_lines = [
            f"Import completed!",
            f"Successfully imported: {success_count} record(s)",
            f"Failed: {len(error_details)} row(s)",
        ]
        
        # Log to console
        _logger.info("=" * 60)
        _logger.info("STAFF IMPORT SUMMARY")
        _logger.info("=" * 60)
        _logger.info(f"Total rows processed: {len(rows)}")
        _logger.info(f"Successful imports: {success_count}")
        _logger.info(f"Failed imports: {len(error_details)}")
        
        if error_details:
            _logger.info("-" * 40)
            _logger.info("ERRORS:")
            for error in error_details:
                _logger.warning(error)
        _logger.info("=" * 60)
        
        # Show user feedback via UserError if there were errors, else notification
        if error_details:
            summary_lines.append("")
            summary_lines.append("Errors:")
            summary_lines.extend([f"  • {e}" for e in error_details])
            raise UserError(_("\n".join(summary_lines)))
        else:
            # Return action to display employees list
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Import Successful'),
                    'message': _('Successfully imported %d employee(s).') % success_count,
                    'type': 'success',
                    'sticky': False,
                    'next': {
                        'type': 'ir.actions.act_window',
                        'name': _('Employees'),
                        'res_model': 'employee.onboarding',
                        'view_mode': 'tree,form',
                        'target': 'current',
                    }
                }
            }
