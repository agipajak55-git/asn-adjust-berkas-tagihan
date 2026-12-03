# ASN Adjust Berkas Tagihan (`asn_sale_print_adjustment`) — Odoo 16 Community

Repository ini berisi modul baru **`asn_sale_print_adjustment`** khusus untuk **PT. AGI SOLUSI NEGERI** (Odoo 16 Community).
Modul ini **100% terpisah** dan **tidak mengubah** modul eksisting (`agi_report`, `asn_surat_permohonan_pembayaran`, `sale`, maupun jurnal akuntansi).

---

## Panduan Instalasi untuk Tim IT (Odoo Live PT. ASN)

> **Catatan Penting Struktur Folder:**
> Folder modul Odoo-nya adalah **`asn_sale_print_adjustment/`** (di dalam repository ini).
> Pastikan yang ditaruh di dalam `addons_path` Odoo adalah folder **`asn_sale_print_adjustment/`** (jangan me-rename foldernya), karena XML ID modul mengacu ke `asn_sale_print_adjustment.*`.

### Opsi A — Salin langsung subfolder `asn_sale_print_adjustment` ke `custom-addons` (Disarankan)
```bash
# 1. Clone ke folder sementara
cd /tmp
git clone https://github.com/agipajak55-git/asn-adjust-berkas-tagihan.git

# 2. Salin folder modul asn_sale_print_adjustment ke direktori custom addons Odoo
# (sesuaikan dengan addons_path di odoo.conf)
cp -r /tmp/asn-adjust-berkas-tagihan/asn_sale_print_adjustment /path/to/custom-addons/sales_marketing/
```

### Opsi B — Clone repo dan tambahkan ke `addons_path`
Jika ingin tetap terhubung via `git pull`, clone repo ini lalu tambahkan path `/path/to/asn-adjust-berkas-tagihan` ke parameter `addons_path` di `odoo.conf`.

### Langkah Aktivasi di Odoo
1. Restart container / service Odoo 16 agar direktori modul baru terbaca.
2. Login sebagai Administrator dengan **Developer Mode** aktif.
3. Buka **Apps → Update Apps List → Update**.
4. Cari **`asn_sale_print_adjustment`** (*ASN Sales Order Print Adjustment*) dan klik **Activate / Install**.

---

## Ringkasan Fitur
Detail lengkap penggunaan dan format cetakan PT. ASN tersedia di [asn_sale_print_adjustment/README.md](asn_sale_print_adjustment/README.md).
