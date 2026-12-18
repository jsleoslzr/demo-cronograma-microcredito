import os
import sys
import unittest
from decimal import Decimal

# Permite correr las pruebas con: python -m unittest discover demo_cronograma/tests
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from schedule_math import quota_amount, build_schedule, apply_payment  # noqa: E402


class TestQuota(unittest.TestCase):
    def test_quota_sistema_frances(self):
        # 1000 a 5 % por cuota, 3 cuotas: 367.21
        self.assertEqual(quota_amount(1000, "0.05", 3), Decimal("367.21"))

    def test_sin_interes_reparte_igual(self):
        self.assertEqual(quota_amount(300, 0, 3), Decimal("100.00"))

    def test_cuotas_cero_da_error(self):
        with self.assertRaises(ValueError):
            quota_amount(1000, "0.05", 0)


class TestSchedule(unittest.TestCase):
    def test_capital_suma_exacto(self):
        rows = build_schedule(1000, "0.05", 3)
        self.assertEqual(sum(r["capital"] for r in rows), Decimal("1000"))
        self.assertEqual(rows[-1]["saldo"], Decimal("0"))

    def test_cuotas_y_numeros(self):
        rows = build_schedule(1000, "0.05", 3)
        self.assertEqual([r["numero"] for r in rows], [1, 2, 3])
        self.assertEqual(rows[0]["interes"], Decimal("50.00"))
        self.assertEqual(rows[0]["cuota"], Decimal("367.21"))


class TestPayments(unittest.TestCase):
    def _cuotas(self):
        return [{"cuota": Decimal("100"), "pagado": Decimal("0")} for _ in range(3)]

    def test_pago_completo_a_la_mas_antigua(self):
        cuotas = self._cuotas()
        sobrante = apply_payment(cuotas, 100)
        self.assertEqual(sobrante, 0)
        self.assertEqual(cuotas[0]["pagado"], Decimal("100"))
        self.assertEqual(cuotas[1]["pagado"], Decimal("0"))

    def test_pago_parcial_completa_la_incompleta(self):
        cuotas = self._cuotas()
        apply_payment(cuotas, 150)
        apply_payment(cuotas, 60)
        self.assertEqual(cuotas[0]["pagado"], Decimal("100"))
        self.assertEqual(cuotas[1]["pagado"], Decimal("100"))
        self.assertEqual(cuotas[2]["pagado"], Decimal("10"))

    def test_sobrante_cuando_se_paga_de_mas(self):
        cuotas = self._cuotas()
        sobrante = apply_payment(cuotas, 350)
        self.assertEqual(sobrante, Decimal("50"))


if __name__ == "__main__":
    unittest.main()
