# ASN Sales Order Print Adjustment (`asn_sale_print_adjustment`)

Modul terpisah untuk **PT. AGI SOLUSI NEGERI** (Odoo 16 Community, database `based`).
Memiliki form, aturan hak akses (Finance & Admin), Chatter tracking, penyesuaian opsional per baris produk, serta tombol bantu pembulatan yang sama persis dengan modul PT. AGI, namun disesuaikan 100% dengan data dan format dokumen **PT. ASN**:

1. **Invoice / Cetak SO (`INVOICE #<SO>`):**
   - Header perusahaan `PT. AGI SOLUSI NEGERI`, NPWP `0634 9447 9752 6000`, email `agisolusinegeri@gmail.com`, penerima `partner.contact_person` & `mobile`, spacer `5cm` kop surat pre-printed, dan ruang meterai `27mm`.
2. **Kuitansi (`KUITANSI #<SO>`):**
   - Keterangan `Sudah Termasuk Pajak-Pajak Negara` dan harga item mengikuti centangan `Lampirkan Faktur Pajak`.
   - 3 rekening bank resmi `PT. AGI SOLUSI NEGERI` (Mandiri `138-00-5830000-0`, BRI `0512.01.000779.30.5`, BNI `1371417649`) dan ruang meterai `27mm`.
3. **Surat Permohonan Pembayaran (`<SO>/Perm.Bayar/ASN/<Bulan Romawi>/<Tahun>`):**
   - Rekening utama `Mandiri - KCP Solo Pasar Legi` (`138 00 5830000 0` a.n `PT. AGI SOLUSI NEGERI`) dan format surat resmi ASN.
