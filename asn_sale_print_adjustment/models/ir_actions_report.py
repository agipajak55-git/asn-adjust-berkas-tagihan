from odoo import models
from odoo.tools import pdf


class IrActionsReport(models.Model):
    _inherit = 'ir.actions.report'

    def _render_qweb_pdf(self, report_ref, res_ids=None, data=None):
        report_sudo = self._get_report(report_ref)
        if report_sudo.report_name == 'asn_sale_print_adjustment.report_asn_print_adjustment_bundle' and res_ids:
            ids_list = [res_ids] if isinstance(res_ids, int) else list(res_ids)
            sub_reports = (
                'asn_sale_print_adjustment.action_report_asn_invoice_nota',
                'asn_sale_print_adjustment.action_report_asn_kwitansi',
                'asn_sale_print_adjustment.action_report_asn_surat_permohonan',
            )
            pdf_chunks = []
            for rec_id in ids_list:
                for sub_ref in sub_reports:
                    content, _fmt = super()._render_qweb_pdf(
                        sub_ref,
                        res_ids=[rec_id],
                        data=dict(data or {}),
                    )
                    if content:
                        pdf_chunks.append(content)
            if pdf_chunks:
                return pdf.merge_pdf(pdf_chunks), 'pdf'
        return super()._render_qweb_pdf(report_ref, res_ids=res_ids, data=data)
