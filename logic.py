import json
import os

FILE_DATA = "data_jajan.json"


def simpan_data(data_jajan):
    with open(FILE_DATA, "w", encoding="utf-8") as f:
        json.dump(data_jajan, f, indent=4)


def muat_data():
    if os.path.exists(FILE_DATA):
        try:
            with open(FILE_DATA, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def hitung_saldo(data_jajan, uang_jajan):
    total_jajan = sum(item["harga"] for item in data_jajan)
    sisa_uang = uang_jajan - total_jajan
    return total_jajan, sisa_uang


def grafik_per_jenis(data_jajan):
    if not data_jajan:
        return {}
    hasil = {}
    for item in data_jajan:
        jenis = item["jenis"]
        hasil[jenis] = hasil.get(jenis, 0) + item["harga"]
    return hasil


def tambah_jajan(data_jajan, hari, menu, jenis, harga):
    menu_bersih = menu.strip()
    if not menu_bersih:
        return False, "Nama makanan/minuman tidak boleh kosong!"
    if harga <= 0:
        return False, "Harga harus lebih dari Rp 0!"

    id_baru = max([item["id"] for item in data_jajan], default=0) + 1
    data_jajan.append({
        "id": id_baru,
        "hari": hari,
        "menu": menu_bersih,
        "jenis": jenis,
        "harga": int(harga),
    })
    simpan_data(data_jajan)
    return True, f"Catatan '{menu_bersih}' berhasil ditambahkan!"


def filter_jajan(data_jajan, filter_jenis, cari_menu):
    hasil = data_jajan
    if filter_jenis != "Semua":
        hasil = [x for x in hasil if x["jenis"] == filter_jenis]
    if cari_menu.strip():
        kata = cari_menu.strip().lower()
        hasil = [x for x in hasil if kata in x["menu"].lower()]
    return hasil


def hapus_jajan(data_jajan, id_hapus):
    data_baru = [x for x in data_jajan if x["id"] != id_hapus]
    simpan_data(data_baru)
    return data_baru
