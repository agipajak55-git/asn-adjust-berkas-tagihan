from markupsafe import Markup

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

LINE_ADJUSTMENT_FIELDS = {
    'print_use_line_adjustment',
    'print_nota_price_unit',
    'print_nota_subtotal',
    'print_kwt_price_unit',
    'print_kwt_total',
}


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    print_use_line_adjustment = fields.Boolean(
        string='Sesuaikan',
        default=False,
        copy=False,
        help='Aktifkan untuk menyesuaikan nominal baris produk khusus pada cetakan Nota/Kuitansi.',
    )
    print_nota_price_unit = fields.Float(
        string='Unit Price (Nota)',
        digits='Product Price',
        copy=False,
        help='Harga satuan DPP yang dicetak pada Invoice/Nota.',
    )
    print_nota_subtotal = fields.Monetary(
        string='Amount (Nota)',
        currency_field='currency_id',
        copy=False,
        help='Subtotal DPP yang dicetak pada Invoice/Nota.',
    )
    print_kwt_price_unit = fields.Monetary(
        string='Harga (Kuitansi)',
        currency_field='currency_id',
        copy=False,
        help='Harga satuan yang dicetak pada baris Kuitansi.',
    )
    print_kwt_total = fields.Monetary(
        string='Total (Kuitansi)',
        currency_field='currency_id',
        copy=False,
        help='Total per baris yang dicetak pada baris Kuitansi.',
    )

    @api.onchange('print_use_line_adjustment')
    def _onchange_print_use_line_adjustment(self):
        for line in self:
            if line.print_use_line_adjustment:
                is_empty = not (
                    line.print_nota_price_unit
                    or line.print_nota_subtotal
                    or line.print_kwt_price_unit
                    or line.print_kwt_total
                )
                if is_empty:
                    all_in = bool(getattr(line.order_id, 'lampirkan_faktur_pajak', False))
                    line.print_nota_price_unit = line.price_unit
                    line.print_nota_subtotal = line.price_subtotal
                    line.print_kwt_price_unit = line.price_reduce_taxinc if all_in else line.price_unit
                    line.print_kwt_total = line.price_total if all_in else line.price_subtotal

    @api.onchange('print_nota_price_unit')
    def _onchange_print_nota_price_unit(self):
        for line in self:
            if line.print_use_line_adjustment:
                currency = line.currency_id or line.order_id.currency_id
                raw = (line.product_uom_qty or 0.0) * (line.print_nota_price_unit or 0.0)
                line.print_nota_subtotal = currency.round(raw) if currency else raw

    @api.onchange('print_kwt_price_unit')
    def _onchange_print_kwt_price_unit(self):
        for line in self:
            if line.print_use_line_adjustment:
                currency = line.currency_id or line.order_id.currency_id
                raw = (line.product_uom_qty or 0.0) * (line.print_kwt_price_unit or 0.0)
                line.print_kwt_total = currency.round(raw) if currency else raw

    def _check_print_line_access(self):
        if not self.env.su and not self.env.user.has_group('asn_sale_print_adjustment.group_asn_sale_print_adjustment'):
            raise AccessError(_(
                'Anda tidak memiliki hak akses untuk mengubah penyesuaian baris Print Adjustment. '
                'Hanya akun Finance dan Admin yang diperbolehkan.'
            ))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if LINE_ADJUSTMENT_FIELDS & set(vals.keys()):
                if any(vals.get(f) for f in LINE_ADJUSTMENT_FIELDS if f in vals):
                    self._check_print_line_access()
        return super().create(vals_list)

    def write(self, vals):
        changed_fields = sorted(LINE_ADJUSTMENT_FIELDS & set(vals.keys()))
        if not changed_fields:
            return super().write(vals)

        self._check_print_line_access()
        old_snapshots = {
            line.id: {f: line[f] for f in changed_fields}
            for line in self
        }
        res = super().write(vals)

        logs_by_order = {}
        for line in self:
            if not line.order_id:
                continue
            diffs = []
            for f in changed_fields:
                old_val = old_snapshots[line.id][f]
                new_val = line[f]
                if old_val != new_val:
                    label = self._fields[f].string
                    diffs.append(f"{label}: {old_val} &rarr; {new_val}")
            if diffs:
                prod_label = line.product_id.display_name or line.name or f"Line #{line.id}"
                logs_by_order.setdefault(line.order_id, []).append(
                    f"<li><strong>{prod_label}</strong>: {', '.join(diffs)}</li>"
                )

        for order, items in logs_by_order.items():
            body = Markup(
                "<p><strong>Penyesuaian Baris Print Adjustment:</strong></p><ul>%s</ul>"
                % ''.join(items)
            )
            order.message_post(body=body)

        return res

    def get_print_line_values(self, all_in=False):
        """Ambil nilai cetak baris produk (override jika aktif, fallback ke sistem)."""
        self.ensure_one()
        use_adj = bool(self.order_id.print_use_adjustment and self.print_use_line_adjustment)
        if use_adj:
            return {
                'use_adjustment': True,
                'nota_price_unit': self.print_nota_price_unit,
                'nota_subtotal': self.print_nota_subtotal,
                'kwt_price_unit': self.print_kwt_price_unit,
                'kwt_total': self.print_kwt_total,
            }
        return {
            'use_adjustment': False,
            'nota_price_unit': self.price_unit,
            'nota_subtotal': self.price_subtotal,
            'kwt_price_unit': self.price_reduce_taxinc if all_in else self.price_unit,
            'kwt_total': self.price_total if all_in else self.price_subtotal,
        }
