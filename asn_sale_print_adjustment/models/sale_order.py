from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from odoo.tools import float_compare

from .terbilang import amount_to_terbilang

ADJUSTMENT_FIELDS = {
    'print_use_adjustment',
    'print_amount_untaxed',
    'print_amount_tax',
    'print_amount_total',
    'print_adjustment_note',
}

_BULAN_ID = {
    1: 'Januari', 2: 'Februari', 3: 'Maret', 4: 'April',
    5: 'Mei', 6: 'Juni', 7: 'Juli', 8: 'Agustus',
    9: 'September', 10: 'Oktober', 11: 'November', 12: 'Desember',
}

_ROMAN_MONTH = {
    1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V', 6: 'VI',
    7: 'VII', 8: 'VIII', 9: 'IX', 10: 'X', 11: 'XI', 12: 'XII',
}

_PENERIMA_LABELS = {
    'kuasa': 'Kuasa Pengguna Anggaran',
    'bendahara': 'Bendahara Pengeluaran',
    'pejabat': 'Pejabat Pembuat Komitmen',
}


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    print_use_adjustment = fields.Boolean(
        string='Gunakan Nominal Print Adjustment',
        default=False,
        copy=False,
        tracking=True,
        help='Aktifkan untuk mencetak berkas tagihan menggunakan nominal Untaxed, Taxes, '
             'dan Total khusus cetakan tanpa mengubah nilai Sales Order atau Akuntansi.',
    )
    print_amount_untaxed = fields.Monetary(
        string='Untaxed Amount (Cetakan)',
        currency_field='currency_id',
        copy=False,
        tracking=True,
        help='Nominal DPP / Untaxed Amount yang akan dicetak pada berkas tagihan.',
    )
    print_amount_tax = fields.Monetary(
        string='Taxes (Cetakan)',
        currency_field='currency_id',
        copy=False,
        tracking=True,
        help='Nominal PPN / Taxes yang akan dicetak pada berkas tagihan.',
    )
    print_amount_total = fields.Monetary(
        string='Total PO (Cetakan)',
        currency_field='currency_id',
        copy=False,
        tracking=True,
        help='Nominal Total akhir sesuai PO/Kontrak yang akan dicetak pada berkas tagihan.',
    )
    print_adjustment_diff = fields.Monetary(
        string='Selisih dari Nilai SO',
        currency_field='currency_id',
        compute='_compute_print_adjustment_values',
        store=False,
        help='Selisih antara Total PO (Cetakan) dengan Total asli Sales Order.',
    )
    print_adjustment_note = fields.Char(
        string='Catatan Penyesuaian',
        copy=False,
        tracking=True,
        help='Catatan internal di tab Print Adjustment (misalnya alasan pembulatan PO).',
    )
    print_terbilang = fields.Char(
        string='Terbilang (Cetakan)',
        compute='_compute_print_adjustment_values',
        store=False,
    )
    print_line_ids = fields.One2many(
        comodel_name='sale.order.line',
        inverse_name='order_id',
        string='Penyesuaian Baris Produk',
        domain=[('display_type', '=', False)],
        copy=False,
    )

    @api.depends(
        'print_use_adjustment',
        'print_amount_untaxed',
        'print_amount_tax',
        'print_amount_total',
        'amount_untaxed',
        'amount_tax',
        'amount_total',
        'currency_id',
    )
    def _compute_print_adjustment_values(self):
        for order in self:
            currency_label = 'Rupiah'
            if order.currency_id and order.currency_id.name != 'IDR':
                currency_label = order.currency_id.currency_unit_label or order.currency_id.name

            if order.print_use_adjustment:
                order.print_adjustment_diff = order.print_amount_total - order.amount_total
                target_total = order.print_amount_total
            else:
                order.print_adjustment_diff = 0.0
                target_total = order.amount_total

            order.print_terbilang = amount_to_terbilang(target_total, currency_label=currency_label)

    @api.onchange('print_use_adjustment')
    def _onchange_print_use_adjustment(self):
        for order in self:
            if order.print_use_adjustment:
                is_empty = (
                    not order.print_amount_untaxed
                    and not order.print_amount_tax
                    and not order.print_amount_total
                )
                if is_empty and (order.amount_total or order.amount_untaxed):
                    order.print_amount_untaxed = order.amount_untaxed
                    order.print_amount_tax = order.amount_tax
                    order.print_amount_total = order.amount_total

    @api.onchange('print_amount_untaxed', 'print_amount_tax')
    def _onchange_print_amount_components(self):
        for order in self:
            if order.print_use_adjustment:
                order.print_amount_total = (order.print_amount_untaxed or 0.0) + (order.print_amount_tax or 0.0)

    def _check_print_adjustment_access(self):
        if not self.env.su and not self.env.user.has_group('asn_sale_print_adjustment.group_asn_sale_print_adjustment'):
            raise AccessError(_(
                'Anda tidak memiliki hak akses untuk mengubah nominal Print Adjustment. '
                'Hanya akun Finance dan Admin yang diperbolehkan.'
            ))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if ADJUSTMENT_FIELDS & set(vals.keys()):
                has_non_default = any(vals.get(field) for field in ADJUSTMENT_FIELDS if field in vals)
                if has_non_default:
                    self._check_print_adjustment_access()
        return super().create(vals_list)

    def write(self, vals):
        if ADJUSTMENT_FIELDS & set(vals.keys()):
            self._check_print_adjustment_access()
        return super().write(vals)

    def action_reset_print_adjustment(self):
        """Salin ulang nilai asli Sales Order ke field Print Adjustment (header & baris)."""
        self._check_print_adjustment_access()
        for order in self:
            order.write({
                'print_use_adjustment': True,
                'print_amount_untaxed': order.amount_untaxed,
                'print_amount_tax': order.amount_tax,
                'print_amount_total': order.amount_total,
            })
            for line in order.order_line.filtered(lambda l: not l.display_type):
                line.write({
                    'print_use_line_adjustment': False,
                    'print_nota_price_unit': 0.0,
                    'print_nota_subtotal': 0.0,
                    'print_kwt_price_unit': 0.0,
                    'print_kwt_total': 0.0,
                })
        return True

    @staticmethod
    def _snap_near_round(value, currency=None):
        """Rapikan angka yang selisih tipis (<= Rp 5 dari kelipatan 1.000, atau <= Rp 2 dari 100)."""
        rounded = currency.round(value or 0.0) if currency else round(value or 0.0)
        if rounded > 1000.0:
            nearest_1000 = round(rounded / 1000.0) * 1000.0
            if 0 < abs(rounded - nearest_1000) <= 5.0:
                return nearest_1000
        if rounded > 100.0:
            nearest_100 = round(rounded / 100.0) * 100.0
            if 0 < abs(rounded - nearest_100) <= 2.0:
                return nearest_100
        return rounded

    def action_auto_round_print_lines(self):
        """Deteksi dan rapikan baris produk yang selisih pembulatan ±Rp 1-5."""
        self._check_print_adjustment_access()
        for order in self:
            if not order.print_use_adjustment:
                order.write({
                    'print_use_adjustment': True,
                    'print_amount_untaxed': order.amount_untaxed,
                    'print_amount_tax': order.amount_tax,
                    'print_amount_total': order.amount_total,
                })

            all_in = bool(getattr(order, 'lampirkan_faktur_pajak', False))
            currency = order.currency_id or order.pricelist_id.currency_id

            for line in order.order_line.filtered(lambda l: not l.display_type):
                orig_unit = line.price_reduce_taxinc if all_in else line.price_unit
                orig_total = line.price_total if all_in else line.price_subtotal

                rounded_unit = currency.round(orig_unit) if currency else round(orig_unit)
                rounded_total = currency.round(orig_total) if currency else round(orig_total)

                snapped_unit = self._snap_near_round(orig_unit, currency=currency)
                if snapped_unit != rounded_unit:
                    raw_total = (line.product_uom_qty or 0.0) * snapped_unit
                    snapped_total = currency.round(raw_total) if currency else round(raw_total)
                else:
                    snapped_total = self._snap_near_round(orig_total, currency=currency)

                if snapped_unit != rounded_unit or snapped_total != rounded_total:
                    line.write({
                        'print_use_line_adjustment': True,
                        'print_nota_price_unit': line.price_unit,
                        'print_nota_subtotal': line.price_subtotal,
                        'print_kwt_price_unit': snapped_unit,
                        'print_kwt_total': snapped_total,
                    })
        return True

    def action_sync_print_total_from_lines(self):
        """Hitung ulang Total PO (Cetakan) atau Untaxed Amount dari rincian baris yang aktif."""
        self._check_print_adjustment_access()
        for order in self:
            if not order.print_use_adjustment:
                order.print_use_adjustment = True
            all_in = bool(getattr(order, 'lampirkan_faktur_pajak', False))
            lines = order.order_line.filtered(lambda l: not l.display_type)

            sum_nota = 0.0
            sum_kwt = 0.0
            for line in lines:
                vals = line.get_print_line_values(all_in=all_in)
                sum_nota += vals['nota_subtotal']
                sum_kwt += vals['kwt_total']

            if all_in:
                untaxed = order.print_amount_untaxed or order.amount_untaxed
                tax = order.print_amount_tax or order.amount_tax
                order.write({
                    'print_amount_untaxed': untaxed,
                    'print_amount_tax': tax,
                    'print_amount_total': sum_kwt,
                })
            else:
                tax = order.print_amount_tax if order.print_use_adjustment else order.amount_tax
                order.write({
                    'print_amount_untaxed': sum_nota,
                    'print_amount_tax': tax,
                    'print_amount_total': sum_nota + tax,
                })
        return True

    def action_open_print_adjustment_wizard(self):
        """Buka pop-up wizard untuk preview atau cetak berkas tagihan secara satuan/gabungan."""
        self.ensure_one()
        return {
            'name': _('Print Adjustment - %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'asn.print.adjustment.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_sale_order_id': self.id,
            },
        }

    def get_print_amounts(self):
        """Sumber angka tunggal untuk seluruh template berkas tagihan Print Adjustment PT. ASN."""
        self.ensure_one()
        precision = self.currency_id.rounding if self.currency_id else 0.01

        if self.print_use_adjustment:
            untaxed = self.print_amount_untaxed
            tax = self.print_amount_tax
            total = self.print_amount_total
        else:
            untaxed = self.amount_untaxed
            tax = self.amount_tax
            total = self.amount_total

        diff_untaxed = untaxed - self.amount_untaxed
        diff_tax = tax - self.amount_tax
        diff_rounding = total - (untaxed + tax)
        diff_total = total - self.amount_total

        return {
            'use_adjustment': self.print_use_adjustment,
            'amount_untaxed': untaxed,
            'amount_tax': tax,
            'amount_total': total,
            'original_untaxed': self.amount_untaxed,
            'original_tax': self.amount_tax,
            'original_total': self.amount_total,
            'diff_untaxed': diff_untaxed,
            'diff_tax': diff_tax,
            'diff_rounding': diff_rounding,
            'diff_total': diff_total,
            'has_diff_untaxed': float_compare(diff_untaxed, 0.0, precision_rounding=precision) != 0,
            'has_diff_tax': float_compare(diff_tax, 0.0, precision_rounding=precision) != 0,
            'has_diff_rounding': float_compare(diff_rounding, 0.0, precision_rounding=precision) != 0,
            'has_diff_total': float_compare(diff_total, 0.0, precision_rounding=precision) != 0,
            'terbilang': self.print_terbilang,
            'terbilang_upper': (self.print_terbilang or '').upper(),
            'total_id_dot': self._format_idr_dot(total),
        }

    @staticmethod
    def _format_idr_dot(amount):
        """Format angka bulat dengan pemisah ribuan titik ala Indonesia (misal 9.660.000)."""
        return f"{int(round(amount or 0.0)):,}".replace(',', '.')

    @staticmethod
    def _format_date_id(dt_val, zero_pad_day=True):
        """Format date/datetime menjadi tanggal Bahasa Indonesia."""
        if not dt_val:
            return ''
        d = dt_val.date() if hasattr(dt_val, 'date') else dt_val
        day_str = f"{d.day:02d}" if zero_pad_day else str(d.day)
        month_str = _BULAN_ID.get(d.month, '')
        return f"{day_str} {month_str} {d.year}"

    def get_print_po_number(self):
        """Ambil nomor PO/Kontrak dari field ASN yang sudah ada atau client_order_ref/name."""
        self.ensure_one()
        return getattr(self, 'nomor_dasar_pekerjaan', False) or self.client_order_ref or self.name or '-'

    def get_print_metadata(self):
        """Ambil metadata cetak sesuai field custom PT. ASN pada database based."""
        self.ensure_one()
        tanggal_print = getattr(self, 'tanggal_print', False)
        print_date = tanggal_print or fields.Date.context_today(self)
        d_print = print_date.date() if hasattr(print_date, 'date') else print_date

        tgl_dasar = getattr(self, 'tgl_dasar_pekerjaan', False) or self.date_order
        dasar_pekerjaan = getattr(self, 'dasar_pekerjaan', False) or 'Purchase Order'
        nomor_dasar = self.get_print_po_number()
        first_line = self.order_line.filtered(lambda l: not l.display_type)[:1]
        jenis_pekerjaan = (
            getattr(self, 'jenis_pekerjaan', False)
            or (first_line.name if first_line else '')
            or 'Pengadaan Barang/Jasa'
        )
        lampirkan_faktur = bool(getattr(self, 'lampirkan_faktur_pajak', False))
        opsi_penerima_val = getattr(self, 'opsi_penerima', False)
        penerima_label = _PENERIMA_LABELS.get(opsi_penerima_val, 'Pejabat Pembuat Komitmen / Bendahara')

        who_sign = getattr(self, 'who_sign', False) or self.user_id or self.env.user
        if hasattr(self, 'get_penandatangan'):
            ttd = self.get_penandatangan()
            signer_name = ttd.get('nama') or (who_sign.name if who_sign else self.company_id.name)
            signer_title = ttd.get('jabatan') or 'Staff Finance & Accounting'
        else:
            signer_name = who_sign.name if who_sign else self.company_id.name
            signer_title = False
            if 'hr.employee' in self.env and who_sign:
                emp = self.env['hr.employee'].sudo().search([('user_id', '=', who_sign.id)], limit=1)
                if emp:
                    signer_title = emp.job_title or (emp.job_id.name if emp.job_id else False)
            if not signer_title and who_sign and who_sign.partner_id:
                signer_title = who_sign.partner_id.function
            if not signer_title:
                signer_title = 'Staff Finance & Accounting'

        partner = self.partner_id
        contact_name = (
            getattr(partner, 'contact_person', False)
            or getattr(partner, 'x_contact_person', False)
        )
        contact_child = partner.child_ids.filtered(lambda c: c.type == 'contact')[:1]
        if not contact_name and contact_child:
            contact_name = contact_child.name
        contact_phone = partner.mobile or partner.phone or (
            (contact_child.mobile or contact_child.phone) if contact_child else ''
        )

        return {
            'year': d_print.year,
            'roman_month': _ROMAN_MONTH.get(d_print.month, ''),
            'date_padded': self._format_date_id(tanggal_print, zero_pad_day=True) if tanggal_print else '',
            'date_plain': self._format_date_id(d_print, zero_pad_day=False),
            'dasar_pekerjaan': dasar_pekerjaan,
            'nomor_dasar_pekerjaan': nomor_dasar,
            'tgl_dasar_pekerjaan': self._format_date_id(tgl_dasar, zero_pad_day=False) if tgl_dasar else '',
            'jenis_pekerjaan': jenis_pekerjaan,
            'lampirkan_faktur_pajak': lampirkan_faktur,
            'lampiran_count': '4 (empat)' if lampirkan_faktur else '3 (tiga)',
            'penerima_label': penerima_label,
            'signer_name': signer_name,
            'signer_title': signer_title,
            'contact_name': contact_name or '',
            'contact_phone': contact_phone or '',
        }

    def get_print_bank_info(self):
        """Daftar rekening bank resmi PT. AGI SOLUSI NEGERI (Kuitansi & Surat Permohonan)."""
        self.ensure_one()
        company_name = self.company_id.name or 'PT. AGI SOLUSI NEGERI'
        return {
            'primary': {
                'bank_name': 'Mandiri - KCP Solo Pasar Legi',
                'acc_number': '138 00 5830000 0',
                'acc_holder': company_name,
            },
            'accounts': [
                f'Bank Mandiri KCP Solo Pasar Legi No Rek. 138-00-5830000-0 a.n {company_name}',
                f'BRI KCP Palur No Rek. 0512.01.000779.30.5 a.n {company_name}',
                f'BNI Cabang Surakarta No Rek. 1371417649 a.n {company_name}',
            ],
        }
