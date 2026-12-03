{
    'name': 'ASN Sales Order Print Adjustment',
    'version': '16.0.1.0.0',
    'category': 'Sales/Sales',
    'summary': 'Penyesuaian nominal cetak berkas tagihan Sales Order PT. AGI SOLUSI NEGERI (Invoice/Nota, Kuitansi, Surat Permohonan Pembayaran) tanpa mengubah nilai sistem.',
    'description': """
ASN Sales Order Print Adjustment
================================
Modul terpisah untuk PT. AGI SOLUSI NEGERI (Odoo 16 Community) untuk menyesuaikan
nominal cetak berkas tagihan Sales Order (Invoice/Nota, Kuitansi, dan Surat
Permohonan Pembayaran) agar sama dengan nilai PO/Kontrak customer tanpa mengubah
perhitungan Sales Order, pajak, maupun jurnal akuntansi yang sudah berjalan.
    """,
    'author': 'PT. AGI SOLUSI NEGERI',
    'license': 'LGPL-3',
    'depends': [
        'sale',
        'account',
        'mail',
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/sale_order_views.xml',
        'wizard/print_adjustment_wizard_views.xml',
        'report/report_templates_common.xml',
        'report/report_invoice_nota.xml',
        'report/report_kwitansi.xml',
        'report/report_surat_permohonan.xml',
        'report/report_print_adjustment_bundle.xml',
        'report/print_adjustment_reports.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
