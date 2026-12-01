# Odoo 18 ERP Setup — Kedai Kopi ZAMCO, Malang

Proyek implementasi sistem ERP **Odoo 18** untuk **Kedai Kopi ZAMCO, Malang** (Jl. Arumba No. 34, Tunggulwulung, Lowokwaru) berdasarkan hasil wawancara operasional kafe.

## Modul Odoo 18 yang Digunakan (6 Modul)
1. **Purchase (`purchase`)** — Pengadaan bahan baku mingguan ke 4 pemasok (*Outlet Susu Resmi*, *Roastery Kopi Malang*, *Supplier Buah & Bahan Minuman Segar*, *Supplier Bahan Dapur & Sembako Malang*), termasuk pembelian susu per `Karton (12 L)`.
2. **Inventory (`stock`)** — Manajemen stok mingguan (6 *Reordering Rules*), konversi satuan otomatis, dan pemisahan lokasi `ZMC/Gudang Utama` → `Area Bar` & `Area Dapur`.
3. **Manufacturing (`mrp`)** — Produksi bahan *in-house* (`Selai Buah` & `Gula Cair`) serta 26 *Bill of Materials* (BoM tipe *Kit*) untuk pemotongan stok bahan baku otomatis tiap penjualan menu.
4. **Point of Sale (`point_of_sale`)** — Kasir kafe **`Kasir Kedai Kopi ZAMCO`** dengan 26 menu (Coffee, Non-Coffee, Rice Bowl & Mains, Snacks) dan metode bayar *Tunai (Cash)* serta *QRIS / Transfer Bank*.
5. **Invoicing (`account`)** — Pencatatan *Vendor Bills* pembelian bahan baku serta jurnal pendapatan dari sesi kasir POS.
6. **Employees (`hr`)** — Struktur peran 3 departemen: *Manajemen*, *Bar (Minuman)*, dan *Dapur (Makanan)*.

## Struktur File
- `setup_zamco.py` — Skrip utama yang idempotent untuk memasang modul, mengisi master data, BoM, serta contoh transaksi (aman tanpa *hardcoded password*).
- `zamco_data.py` — Definisi data kafe, pemasok, 22 bahan baku, 2 bahan olahan *in-house*, 26 menu ZAMCO, BoM, aturan stok mingguan, dan contoh transaksi POS.
- `odoo_client.py` — Pembungkus ringan JSON-RPC (`/jsonrpc`) untuk Odoo 18.

## Cara Menjalankan di Database Odoo 18 Baru
1. Pastikan **Odoo 18** dan **PostgreSQL** berjalan di `http://localhost:8069`, lalu buat database baru (misalnya `project_kelompok5`) melalui `http://localhost:8069/web/database/manager`.
2. Jalankan skrip setup menggunakan Python (bawaan Windows atau bawaan Odoo):
   ```powershell
   python setup_zamco.py --db project_kelompok5 --user EMAIL_ADMIN_ODOO
   ```
   Skrip akan meminta password Odoo secara aman di terminal.
3. Untuk mengecek jumlah data yang sudah masuk tanpa mengubah isi database:
   ```powershell
   python setup_zamco.py --db project_kelompok5 --user EMAIL_ADMIN_ODOO --verify-only
   ```
   *(Opsional: tambahkan `--skip-samples` jika hanya ingin mengisi master data & BoM tanpa contoh transaksi PO/MO/POS.)*
