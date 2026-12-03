from odoo import fields, models


class AsnPrintAdjustmentWizard(models.TransientModel):
    _name = 'asn.print.adjustment.wizard'
    _description = 'Wizard Cetak Berkas Tagihan Sales Order PT. ASN (Adjustment)'

    sale_order_id = fields.Many2one(
        comodel_name='sale.order',
        string='Sales Order',
        required=True,
        readonly=True,
    )
    currency_id = fields.Many2one(
        related='sale_order_id.currency_id',
        readonly=True,
    )
    print_use_adjustment = fields.Boolean(
        related='sale_order_id.print_use_adjustment',
        readonly=True,
    )
    amount_total = fields.Monetary(
        related='sale_order_id.amount_total',
        string='Total SO (Sistem)',
        currency_field='currency_id',
        readonly=True,
    )
    print_amount_untaxed = fields.Monetary(
        related='sale_order_id.print_amount_untaxed',
        currency_field='currency_id',
        readonly=True,
    )
    print_amount_tax = fields.Monetary(
        related='sale_order_id.print_amount_tax',
        currency_field='currency_id',
        readonly=True,
    )
    print_amount_total = fields.Monetary(
        related='sale_order_id.print_amount_total',
        currency_field='currency_id',
        readonly=True,
    )
    print_adjustment_diff = fields.Monetary(
        related='sale_order_id.print_adjustment_diff',
        currency_field='currency_id',
        readonly=True,
    )
    print_terbilang = fields.Char(
        related='sale_order_id.print_terbilang',
        readonly=True,
    )

    def action_print_all(self):
        self.ensure_one()
        return self.env.ref(
            'asn_sale_print_adjustment.action_report_asn_print_adjustment_bundle'
        ).report_action(self.sale_order_id)

    def action_print_invoice_nota(self):
        self.ensure_one()
        return self.env.ref(
            'asn_sale_print_adjustment.action_report_asn_invoice_nota'
        ).report_action(self.sale_order_id)

    def action_print_kwitansi(self):
        self.ensure_one()
        return self.env.ref(
            'asn_sale_print_adjustment.action_report_asn_kwitansi'
        ).report_action(self.sale_order_id)

    def action_print_surat_permohonan(self):
        self.ensure_one()
        return self.env.ref(
            'asn_sale_print_adjustment.action_report_asn_surat_permohonan'
        ).report_action(self.sale_order_id)
