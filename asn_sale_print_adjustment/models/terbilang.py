_SATUAN = [
    '', 'Satu', 'Dua', 'Tiga', 'Empat', 'Lima',
    'Enam', 'Tujuh', 'Delapan', 'Sembilan', 'Sepuluh', 'Sebelas',
]


def _terbilang_int(n):
    """Konversi bilangan bulat non-negatif menjadi teks Bahasa Indonesia."""
    n = int(n)
    if n < 12:
        return _SATUAN[n]
    if n < 20:
        return f"{_terbilang_int(n - 10)} Belas"
    if n < 100:
        puluhan, sisa = divmod(n, 10)
        hasil = f"{_terbilang_int(puluhan)} Puluh"
        return f"{hasil} {_terbilang_int(sisa)}".strip()
    if n < 200:
        return f"Seratus {_terbilang_int(n - 100)}".strip()
    if n < 1000:
        ratusan, sisa = divmod(n, 100)
        hasil = f"{_terbilang_int(ratusan)} Ratus"
        return f"{hasil} {_terbilang_int(sisa)}".strip()
    if n < 2000:
        return f"Seribu {_terbilang_int(n - 1000)}".strip()
    if n < 1_000_000:
        ribuan, sisa = divmod(n, 1000)
        hasil = f"{_terbilang_int(ribuan)} Ribu"
        return f"{hasil} {_terbilang_int(sisa)}".strip()
    if n < 1_000_000_000:
        jutaan, sisa = divmod(n, 1_000_000)
        hasil = f"{_terbilang_int(jutaan)} Juta"
        return f"{hasil} {_terbilang_int(sisa)}".strip()
    if n < 1_000_000_000_000:
        miliar, sisa = divmod(n, 1_000_000_000)
        hasil = f"{_terbilang_int(miliar)} Miliar"
        return f"{hasil} {_terbilang_int(sisa)}".strip()
    triliun, sisa = divmod(n, 1_000_000_000_000)
    hasil = f"{_terbilang_int(triliun)} Triliun"
    return f"{hasil} {_terbilang_int(sisa)}".strip()


def amount_to_terbilang(amount, currency_label='Rupiah'):
    """Konversi nominal angka menjadi kalimat Terbilang Bahasa Indonesia."""
    if amount is None:
        return f"Nol {currency_label}".strip()

    is_negative = amount < 0
    abs_amount = abs(float(amount))
    integer_part = int(abs_amount)
    decimal_str = f"{abs_amount:.2f}".split('.')[1]
    decimal_int = int(decimal_str)

    if integer_part == 0 and decimal_int == 0:
        return f"Nol {currency_label}".strip()

    parts = []
    if is_negative:
        parts.append('Minus')

    if integer_part == 0:
        parts.append('Nol')
    else:
        parts.append(_terbilang_int(integer_part))

    if decimal_int > 0:
        parts.append('Koma')
        parts.append(_terbilang_int(decimal_int))

    if currency_label:
        parts.append(currency_label)

    return ' '.join(part for part in parts if part)
