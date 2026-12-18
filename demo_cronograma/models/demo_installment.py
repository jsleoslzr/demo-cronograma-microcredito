from odoo import api, fields, models


class DemoInstallment(models.Model):
    _name = "demo.installment"
    _description = "Cuota de demostración"
    _order = "number"

    credit_id = fields.Many2one("demo.credit", required=True, ondelete="cascade")
    number = fields.Integer(string="N.º", required=True)
    amount = fields.Float(string="Cuota", required=True)
    paid = fields.Float(string="Pagado")
    pending = fields.Float(string="Pendiente", compute="_compute_pending")

    @api.depends("amount", "paid")
    def _compute_pending(self):
        for line in self:
            line.pending = round(line.amount - line.paid, 2)
