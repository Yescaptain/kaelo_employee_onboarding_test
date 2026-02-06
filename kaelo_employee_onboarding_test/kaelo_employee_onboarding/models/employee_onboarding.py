from odoo import api, fields, models

class EmployeeOnboarding(models.Model):
    _name = 'employee.onboarding'
    _description = 'Employee Onboarding'

    #employee onboarding fields
    full_name = fields.Char(string='Full Name')
    id_number = fields.Char(string='ID Number')
    date_of_birth = fields.Date(string='Date of Birth')
    employee_number = fields.Char(string='Employee Number')
    email = fields.Char(string='Email Address')