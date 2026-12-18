# Demo: cronograma de cuotas para Odoo

Ejemplo público y pequeño de código para Odoo 20. Muestra cómo calcular un cronograma
de cuotas (sistema francés) y cómo repartir un pago entre las cuotas más antiguas que aún deben.

No incluye datos de clientes ni reglas de un negocio en particular.

## Qué hay aquí

- `demo_cronograma/schedule_math.py`: el cálculo, sin dependencias de Odoo. Usa `Decimal` para no perder céntimos.
- `demo_cronograma/tests/`: pruebas del cálculo y de los pagos.
- `demo_cronograma/models/`: un crédito con sus cuotas y un método para registrar pagos.

## Probar las pruebas (no necesita Odoo)

```powershell
cd demo_cronograma
python -m unittest discover tests
```

## Estado

- Las pruebas del cálculo pasan con Python solo.
- El módulo Odoo es mínimo y todavía no está probado en una instancia de Odoo 20.

## Licencia

LGPL-3.0, la misma que usa Odoo.
