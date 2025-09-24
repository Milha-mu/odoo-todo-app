from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date


class TodoTask(models.Model):
    _name = 'todo.task'
    _description = 'Todo Task'
    _inherit = ['mail.thread']

    name = fields.Char(string='Task Name', required=True)
    description = fields.Text(string='Description')
    is_completed = fields.Boolean(string='Completed', default=False)

    priority = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High')
    ], string='Priority', required=True)
    deadline = fields.Date(string='Deadline')

    # dependent field
    urgency_reason = fields.Text(string='Urgency Reason')
    # NEW FIELDS
    completion_date = fields.Datetime(string='Completion Date')
    assigned_to = fields.Many2one('res.users', string='Assigned To')
    assigned_date = fields.Datetime(string='Assignment Date', default=fields.Datetime.now)
    time_estimated = fields.Float(string='Estimated Hours')
    time_actual = fields.Float(string='Actual Hours')
    category_id = fields.Many2one('todo.category', string='Category')
    tag_ids = fields.Many2many('todo.tag', string='Tags')

    # completion_percentage = fields.Float(string='Completion %', default=0.0)
    # image = fields.Binary(string='Task Image')
    # color = fields.Char(string='Color')

    # CONSTRAINT METHODS
    @api.constrains('deadline')
    def _check_deadline(self):
        for task in self:
            if task.deadline and task.deadline < date.today():
                raise ValidationError("Deadline cannot be in the past!")

    @api.constrains('time_estimated')
    def _check_time_estimation(self):
        for task in self:
            if task.time_estimated < 0:
                raise ValidationError("Time estimate cannot be negative!")

    # ADD THIS: Validation during create/write
    @api.model
    def create(self, vals):
        # Validate before creation
        if vals.get('deadline'):
            deadline_date = fields.Date.from_string(vals['deadline'])
            if deadline_date < date.today():
                raise ValidationError("Deadline cannot be in the past!")

        if vals.get('time_estimated', 0) < 0:
            raise ValidationError("Time estimate cannot be negative!")

        return super(TodoTask, self).create(vals)

    def write(self, vals):
        # Validate before update
        if 'deadline' in vals:
            deadline_date = fields.Date.from_string(vals['deadline'])
            if deadline_date < date.today():
                raise ValidationError("Deadline cannot be in the past!")

        if 'time_estimated' in vals and vals['time_estimated'] < 0:
            raise ValidationError("Time estimate cannot be negative!")

        # AUTOMATION LOGIC
        if 'is_completed' in vals and vals['is_completed']:
            # Set completion date
            vals['completion_date'] = fields.Datetime.now()
        # else:  # When unchecking completed
        #     vals['completion_date'] = False  # Clear the date

            # A message to chatter (safe alternative to email)
            for task in self:
                task.message_post(
                    body=f"Task completed on {fields.Datetime.now()}",
                    subject="Task Completed",
                    message_type="comment"
                )

        return super(TodoTask, self).write(vals)

    #
    # @api.depends('is_completed', 'time_actual', 'time_estimated')
    # def _compute_completion_percentage(self):
    #     for task in self:
    #         if task.is_completed:
    #             task.completion_percentage = 100.0
    #         elif task.time_estimated > 0 and task.time_actual > 0:
    #             task.completion_percentage = min(100.0, (task.time_actual / task.time_estimated) * 100)
    #         else:
    #             task.completion_percentage = 0.0

    # completion_percentage = fields.Float(string='Completion %', compute='_compute_completion_percentage', store=True)

    def action_mark_done(self):
        """Mark the task as completed"""
        self.write({'is_completed': True})

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Task Completed!',
                'message': f'Task "{self.name}" marked as done.',
                'type': 'success',
                'sticky': False,
            }
        }


class TodoCategory(models.Model):
    _name = 'todo.category'
    _description = 'Todo Category'

    name = fields.Char(string='Name', required=True)
    description = fields.Text(string='Description')


class TodoTag(models.Model):
    _name = 'todo.tag'
    _description = 'Todo Tag'

    name = fields.Char(string='Name', required=True)
    color = fields.Integer(string='Color Index')
