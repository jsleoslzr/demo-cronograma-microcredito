from decimal import Decimal

from odoo import fields, models
from odoo.exceptions import UserError

from ..schedule_math import apply_payment, build_schedule


class DemoCredit(models.Model):
    _name = "demo.credit"
    _description = "Crédito de demostración"

    name = fields.Char(required=True)
    principal = fields.Float(string="Monto prestado", required=True)
    rate_per_period = fields.Float(string="Tasa por cuota (ej. 0.05 = 5 %)")
    installment_count = fields.Integer(string="Número de cuotas", default=3)
    installment_ids = fields.One2many("demo.installment", "credit_id", string="Cuotas")

    def action_generate_schedule(self):
        for credit in self:
            if credit.installment_ids:
                raise UserError("Este crédito ya tiene cronograma.")
            rows = build_schedule(credit.principal, credit.rate_per_period, credit.installment_count)
            self.env["demo.installment"].create([
                {
                    "credit_id": credit.id,
                    "number": row["numero"],
                    "amount": float(row["cuota"]),
                    "paid": 0.0,
                }
                for row in rows
            ])

    def action_register_payment(self, amount):
        """Reparte el pago entre las cuotas más antiguas que aún deben."""
        self.ensure_one()
        cuotas = [
            {"cuota": Decimal(str(i.amount)), "pagado": Decimal(str(i.paid)), "_rec": i}
            for i in self.installment_ids.sorted("number")
        ]
        sobrante = apply_payment(cuotas, amount)
        for c in cuotas:
            c["_rec"].paid = float(c["pagado"])
        if sobrante > 0:
            raise UserError(f"El pago excede lo que se debe por S/ {float(sobrante):.2f}.")
