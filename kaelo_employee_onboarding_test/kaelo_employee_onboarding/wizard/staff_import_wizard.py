import os, base64, csv, io
from datetime import datetime, date
from odoo import api, fields, models, _
from odoo.exceptions import UserError

class StaffImportWizard(models.TransientModel):
    _name = 'employee.onboarding.import'
    _description = 'Import Employee Onboarding'
    

    csv_file = fields.Binary('CSV File', required=True)
    filename = fields.Char('Filename')

    def default_get(self, fields_list):
        res = super().default_get(fields_list)

        module_path = os.path.dirname(os.path.abspath(__file__))
        csv_path = os.path.join(module_path, '../..', 'sample_data', 'staff_list.csv')

        if os.path.exists(csv_path):
            with open(csv_path, 'rb') as f:
                res['csv_file'] = base64.b64encode(f.read())
                res['filename'] = 'staff_list.csv'
        else:
            raise UserError(_("Sample CSV file not found at %s") % csv_path)

        return res

    def action_import(self):
        data = base64.b64decode(self.csv_file or b'')
        f = io.StringIO(data.decode('utf-8'))
        reader = csv.DictReader(f)
        errors = []
        created = 0
        #import and handling

        seen_employee_numbers = set()
        seen_id_numbers = set()

        for line_no, row in enumerate(reader, start=1):
            full_name = (row.get('full_name') or '').strip()
            id_number = (row.get('id_number') or '').strip()
            dob_raw = (row.get('date_of_birth') or '').strip()
            employee_number = (row.get('employee_number') or '').strip()
            email = (row.get('email') or '').strip()

            missing_fields = []
            if not full_name:
                missing_fields.append('full_name')
            if not id_number:
                missing_fields.append('id_number')
            if not dob_raw:
                missing_fields.append('date_of_birth')
            if not employee_number:
                missing_fields.append('employee_number')

            if missing_fields:
                errors.append(
                    _("Line %s: Missing required field(s): %s") %
                    (line_no, ", ".join(missing_fields))
                )
                continue

            if employee_number in seen_employee_numbers:
                errors.append(
                    _("Line %s: Duplicate employee_number '%s' in the file.") %
                    (line_no, employee_number)
                )
                continue
            seen_employee_numbers.add(employee_number)

            if id_number in seen_id_numbers:
                errors.append(
                    _("Line %s: Duplicate id_number '%s' in the file.") %
                    (line_no, id_number)
                )
                continue
            seen_id_numbers.add(id_number)

            if self.env['employee.onboarding'].search([('employee_number', '=', employee_number)], limit=1):
                errors.append(_("Line %s: employee_number already exists in the database.") % line_no)
                continue

            if self.env['employee.onboarding'].search([('id_number', '=', id_number)], limit=1):
                errors.append(_("Line %s: id_number already exists in the database.") % line_no)
                continue

            try:
                dob_dt = datetime.strptime(dob_raw, '%d/%m/%Y').date()
                if dob_dt > date.today():
                    errors.append(_("Line %s: Date of Birth cannot be in the future.") % line_no)
                    continue
                dob = dob_dt.strftime('%Y-%m-%d')
            except ValueError:
                errors.append(_("Line %s: Invalid Date of Birth '%s'.") % (line_no, dob_raw))
                continue

            self.env['employee.onboarding'].create({
                'full_name': full_name,
                'id_number': id_number,
                'date_of_birth': dob,
                'employee_number': employee_number,
                'email': email,
            })
            self.env.cr.commit() # Store each successful record, since raising UserError rolls back the created records
            created += 1

        summary = _("Imported: %s\nFailed: %s\n") % (created, len(errors))

        if errors:
            error_text = "\n".join(errors)
            raise UserError(summary + "\n\n" + error_text)
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Import Result'),
                    'message': summary,
                    'type': 'success',
                    'sticky': False,
                }
            }
