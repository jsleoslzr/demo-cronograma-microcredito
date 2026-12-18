"""Cálculo de cronograma de cuotas (sistema francés) y reparto de pagos.

Funciones puras, sin dependencias de Odoo: se pueden probar con Python solo.
Usa Decimal para que los centavos no se pierdan por el redondeo de los floats.
"""
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def quota_amount(principal, rate_per_period, n_installments):
    """Cuota fija del sistema francés, redondeada a céntimos.

    rate_per_period: tasa de la cuota, por ejemplo 0.05 para 5 %.
    """
    capital = Decimal(str(principal))
    rate = Decimal(str(rate_per_period))
    n = int(n_installments)
    if n <= 0:
        raise ValueError("El número de cuotas debe ser mayor que cero.")
    if rate == 0:
        return (capital / n).quantize(CENT, ROUND_HALF_UP)
    factor = (1 + rate) ** n
    return (capital * rate * factor / (factor - 1)).quantize(CENT, ROUND_HALF_UP)


def build_schedule(principal, rate_per_period, n_installments):
    """Lista de cuotas con capital, interés y saldo.

    Cada fila es un dict: numero, capital, interes, cuota, saldo.
    La última cuota absorbe la diferencia de redondeo, así el capital suma exacto.
    """
    capital_total = Decimal(str(principal))
    rate = Decimal(str(rate_per_period))
    n = int(n_installments)
    quota = quota_amount(principal, rate_per_period, n)

    saldo = capital_total
    rows = []
    for numero in range(1, n + 1):
        interes = (saldo * rate).quantize(CENT, ROUND_HALF_UP)
        capital = saldo if numero == n else quota - interes
        saldo = saldo - capital
        rows.append({
            "numero": numero,
            "capital": capital,
            "interes": interes,
            "cuota": capital + interes,
            "saldo": saldo,
        })
    return rows


def apply_payment(installments, amount):
    """Reparte un pago entre las cuotas más antiguas que aún deben.

    installments: lista de dicts con "cuota" y "pagado" (Decimal), en orden de número.
    Modifica "pagado" en cada cuota y devuelve el sobrante (0 si el pago fue menor).
    """
    restante = Decimal(str(amount))
    for cuota in installments:
        if restante <= 0:
            break
        pendiente = cuota["cuota"] - cuota["pagado"]
        if pendiente <= 0:
            continue
        aplicado = min(pendiente, restante)
        cuota["pagado"] += aplicado
        restante -= aplicado
    return restante
