"""Master data and transaction definitions for Kedai Kopi ZAMCO, Malang."""

MODULES = ["stock", "purchase", "account", "mrp", "point_of_sale", "hr"]

COMPANY_INFO = {
    "name": "Kedai Kopi ZAMCO",
    "street": "Jl. Arumba No. 34, Tunggulwulung, Lowokwaru",
    "city": "Malang",
    "zip": "65143",
    "email": "zamco.malang@kelompok5.local",
    "company_registry": "Berdiri sejak 2021",
}

VENDORS_AND_CUSTOMERS = [
    {
        "name": "Outlet Susu Resmi (Supplier Susu)",
        "supplier_rank": 1,
        "is_company": True,
        "city": "Malang",
        "comment": "Supplier rutin susu (kebutuhan ~8 karton/bulan @ 12 L)",
    },
    {
        "name": "Roastery Kopi Malang (Supplier Kopi)",
        "supplier_rank": 1,
        "is_company": True,
        "city": "Malang",
        "comment": "Supplier rutin biji kopi espresso blend dan robusta",
    },
    {
        "name": "Supplier Bahan Dapur & Sembako Malang",
        "supplier_rank": 1,
        "is_company": True,
        "city": "Malang",
        "comment": "Supplier beras, ayam, daging sapi, sosis, telur, mie, snack",
    },
    {
        "name": "Supplier Buah & Bahan Minuman Segar",
        "supplier_rank": 1,
        "is_company": True,
        "city": "Malang",
        "comment": "Supplier buah segar (bahan selai), gula pasir, teh, matcha, coklat, yakult, soda",
    },
    {
        "name": "Pelanggan Walk-in ZAMCO",
        "customer_rank": 1,
        "is_company": False,
        "city": "Malang",
    },
]

PRODUCT_CATEGORIES = [
    "Bahan Baku Minuman (Bar)",
    "Bahan Baku Makanan (Dapur)",
    "Bahan Olahan Sendiri (In-House)",
    "Menu Coffee & Specialty",
    "Menu Non-Coffee",
    "Menu Rice Bowl & Makanan",
    "Menu Snacks",
]

POS_CATEGORIES = [
    ("Coffee & Specialty", 1),
    ("Non-Coffee", 2),
    ("Rice Bowl & Mains", 3),
    ("Snacks", 4),
]

# (name, code, prod_cat, uom_key, uom_po_key, std_price, vendor_name, vendor_price)
RAW_MATERIALS = [
    ("Susu UHT Full Cream", "RM-SUSU", "Bahan Baku Minuman (Bar)", "L", "Karton (12 L)", 18000, "Outlet Susu Resmi (Supplier Susu)", 216000),
    ("Biji Kopi Espresso Blend", "RM-KOP-ESP", "Bahan Baku Minuman (Bar)", "kg", "kg", 160000, "Roastery Kopi Malang (Supplier Kopi)", 160000),
    ("Biji Kopi Robusta Lokal", "RM-KOP-ROB", "Bahan Baku Minuman (Bar)", "kg", "kg", 110000, "Roastery Kopi Malang (Supplier Kopi)", 110000),
    ("Bubuk Matcha", "RM-MATCHA", "Bahan Baku Minuman (Bar)", "kg", "kg", 180000, "Supplier Buah & Bahan Minuman Segar", 180000),
    ("Bubuk Coklat", "RM-COKLAT", "Bahan Baku Minuman (Bar)", "kg", "kg", 95000, "Supplier Buah & Bahan Minuman Segar", 95000),
    ("Sirup Hazelnut", "RM-SYR-HAZ", "Bahan Baku Minuman (Bar)", "L", "L", 95000, "Supplier Buah & Bahan Minuman Segar", 95000),
    ("Yakult (Botol)", "RM-YAKULT", "Bahan Baku Minuman (Bar)", "Units", "Units", 2200, "Supplier Buah & Bahan Minuman Segar", 2200),
    ("Air Soda", "RM-SODA", "Bahan Baku Minuman (Bar)", "L", "L", 12000, "Supplier Buah & Bahan Minuman Segar", 12000),
    ("Daun Teh & Lemon", "RM-TEH", "Bahan Baku Minuman (Bar)", "kg", "kg", 60000, "Supplier Buah & Bahan Minuman Segar", 60000),
    ("Buah Segar (Bahan Selai)", "RM-BUAH", "Bahan Baku Minuman (Bar)", "kg", "kg", 28000, "Supplier Buah & Bahan Minuman Segar", 28000),
    ("Gula Pasir", "RM-GULA", "Bahan Baku Minuman (Bar)", "kg", "kg", 17500, "Supplier Buah & Bahan Minuman Segar", 17500),
    ("Beras Putih", "RM-BERAS", "Bahan Baku Makanan (Dapur)", "kg", "kg", 14500, "Supplier Bahan Dapur & Sembako Malang", 14500),
    ("Daging Ayam Fillet", "RM-AYAM", "Bahan Baku Makanan (Dapur)", "kg", "kg", 48000, "Supplier Bahan Dapur & Sembako Malang", 48000),
    ("Daging Sapi Slice", "RM-SAPI", "Bahan Baku Makanan (Dapur)", "kg", "kg", 115000, "Supplier Bahan Dapur & Sembako Malang", 115000),
    ("Sosis", "RM-SOSIS", "Bahan Baku Makanan (Dapur)", "kg", "kg", 65000, "Supplier Bahan Dapur & Sembako Malang", 65000),
    ("Telur Ayam", "RM-TELUR", "Bahan Baku Makanan (Dapur)", "Units", "Units", 2000, "Supplier Bahan Dapur & Sembako Malang", 2000),
    ("Bawang & Cabai Sambal Matah", "RM-MATAH", "Bahan Baku Makanan (Dapur)", "kg", "kg", 45000, "Supplier Bahan Dapur & Sembako Malang", 45000),
    ("Mie Telur", "RM-MIE", "Bahan Baku Makanan (Dapur)", "Units", "Units", 3500, "Supplier Bahan Dapur & Sembako Malang", 3500),
    ("Roti Tawar & Topping Keju Coklat", "RM-ROTI", "Bahan Baku Makanan (Dapur)", "Units", "Units", 7500, "Supplier Bahan Dapur & Sembako Malang", 7500),
    ("Kentang Beku (French Fries)", "RM-KENTANG", "Bahan Baku Makanan (Dapur)", "kg", "kg", 34000, "Supplier Bahan Dapur & Sembako Malang", 34000),
    ("Tahu Tuna Beku", "RM-TAHUTUNA", "Bahan Baku Makanan (Dapur)", "Units", "Units", 8500, "Supplier Bahan Dapur & Sembako Malang", 8500),
    ("Adonan Donat Gula", "RM-DONAT", "Bahan Baku Makanan (Dapur)", "Units", "Units", 3500, "Supplier Bahan Dapur & Sembako Malang", 3500),
]

# (name, code, prod_cat, uom_key, std_price)
INHOUSE_ITEMS = [
    ("Selai Buah (In-House)", "IH-SELAI", "Bahan Olahan Sendiri (In-House)", "kg", 40000),
    ("Gula Cair (Simple Syrup In-House)", "IH-GULACAIR", "Bahan Olahan Sendiri (In-House)", "L", 18000),
]

# (name, code, prod_cat, pos_cat, list_price, std_price)
MENUS = [
    ("Creamy Coffee (Kopi Susu)", "MN-CREAMY", "Menu Coffee & Specialty", "Coffee & Specialty", 25000, 8500),
    ("Brown Coffee", "MN-BROWN", "Menu Coffee & Specialty", "Coffee & Specialty", 25500, 8500),
    ("Hazelnut Shakereto (Ice)", "MN-HAZELNUT", "Menu Coffee & Specialty", "Coffee & Specialty", 28000, 9500),
    ("Mocha Latte (Ice / Hot)", "MN-MOCHA", "Menu Coffee & Specialty", "Coffee & Specialty", 27500, 9500),
    ("Cold Brew Coffee Original", "MN-COLDBREW", "Menu Coffee & Specialty", "Coffee & Specialty", 26000, 7500),
    ("Klasik Manual (Vietnam Drip)", "MN-VIETNAM", "Menu Coffee & Specialty", "Coffee & Specialty", 18000, 5500),
    ("Kopi Tubruk Susu", "MN-TUBRUK", "Menu Coffee & Specialty", "Coffee & Specialty", 15000, 4500),
    ("Paket 3 Creamy Coffee", "MN-PKT-CREAMY", "Menu Coffee & Specialty", "Coffee & Specialty", 70500, 25500),
    ("Paket 3 Brown Coffee", "MN-PKT-BROWN", "Menu Coffee & Specialty", "Coffee & Specialty", 70500, 25500),
    ("Matcha (Ice / Hot)", "MN-MATCHA", "Menu Non-Coffee", "Non-Coffee", 20000, 7000),
    ("Coklat Iced / Choncerto", "MN-COKLAT", "Menu Non-Coffee", "Non-Coffee", 19000, 6500),
    ("Yakult Series (Berry / Orange / Apple)", "MN-YAKULT", "Menu Non-Coffee", "Non-Coffee", 18000, 5500),
    ("Berry / Apple Peach Soda", "MN-SODA", "Menu Non-Coffee", "Non-Coffee", 20000, 5500),
    ("Lemon Tea / Fizz Tea", "MN-TEH", "Menu Non-Coffee", "Non-Coffee", 15000, 3500),
    ("Milk Tea", "MN-MILKTEA", "Menu Non-Coffee", "Non-Coffee", 18000, 5000),
    ("Rice Bowl Chicken Sambal Matah", "MN-RB-CHICKEN", "Menu Rice Bowl & Makanan", "Rice Bowl & Mains", 29000, 12500),
    ("Rice Bowl Beef Sambal Matah", "MN-RB-BEEF-M", "Menu Rice Bowl & Makanan", "Rice Bowl & Mains", 36000, 17500),
    ("Rice Bowl Beef Yakiniku", "MN-RB-BEEF-Y", "Menu Rice Bowl & Makanan", "Rice Bowl & Mains", 36000, 17000),
    ("Rice Bowl Sausage (BBQ / Black Pepper)", "MN-RB-SAUSAGE", "Menu Rice Bowl & Makanan", "Rice Bowl & Mains", 24000, 10500),
    ("Nasi Gila", "MN-NASIGILA", "Menu Rice Bowl & Makanan", "Rice Bowl & Mains", 28000, 11000),
    ("Mi Nyemek", "MN-MINYEMEK", "Menu Rice Bowl & Makanan", "Rice Bowl & Mains", 21000, 7500),
    ("Roti Bakar Keju / Coklat", "MN-ROTIBAKAR", "Menu Snacks", "Snacks", 20750, 7500),
    ("Tahu Tuna", "MN-TAHUTUNA", "Menu Snacks", "Snacks", 20000, 8500),
    ("Kentang Goreng", "MN-KENTANG", "Menu Snacks", "Snacks", 19000, 6500),
    ("Omelet Mie", "MN-OMELET", "Menu Snacks", "Snacks", 16900, 7500),
    ("Donat Gula (2 pcs)", "MN-DONAT", "Menu Snacks", "Snacks", 15000, 7000),
]

INHOUSE_BOMS = [
    ("IH-SELAI", 1.0, [("RM-BUAH", 1.0), ("RM-GULA", 0.3)]),
    ("IH-GULACAIR", 1.5, [("RM-GULA", 1.0)]),
]

MENU_BOMS = [
    ("MN-CREAMY", 1.0, [("RM-KOP-ESP", 0.018), ("RM-SUSU", 0.15), ("IH-GULACAIR", 0.025)]),
    ("MN-BROWN", 1.0, [("RM-KOP-ESP", 0.018), ("RM-SUSU", 0.14), ("IH-GULACAIR", 0.03)]),
    ("MN-HAZELNUT", 1.0, [("RM-KOP-ESP", 0.018), ("RM-SUSU", 0.12), ("RM-SYR-HAZ", 0.025)]),
    ("MN-MOCHA", 1.0, [("RM-KOP-ESP", 0.018), ("RM-SUSU", 0.15), ("RM-COKLAT", 0.02)]),
    ("MN-COLDBREW", 1.0, [("RM-KOP-ESP", 0.025)]),
    ("MN-VIETNAM", 1.0, [("RM-KOP-ROB", 0.018), ("RM-SUSU", 0.04)]),
    ("MN-TUBRUK", 1.0, [("RM-KOP-ROB", 0.015), ("RM-SUSU", 0.04), ("IH-GULACAIR", 0.02)]),
    ("MN-PKT-CREAMY", 1.0, [("RM-KOP-ESP", 0.054), ("RM-SUSU", 0.45), ("IH-GULACAIR", 0.075)]),
    ("MN-PKT-BROWN", 1.0, [("RM-KOP-ESP", 0.054), ("RM-SUSU", 0.42), ("IH-GULACAIR", 0.09)]),
    ("MN-MATCHA", 1.0, [("RM-MATCHA", 0.015), ("RM-SUSU", 0.15), ("IH-GULACAIR", 0.02)]),
    ("MN-COKLAT", 1.0, [("RM-COKLAT", 0.025), ("RM-SUSU", 0.15), ("IH-GULACAIR", 0.02)]),
    ("MN-YAKULT", 1.0, [("RM-YAKULT", 1.0), ("IH-SELAI", 0.03), ("IH-GULACAIR", 0.015)]),
    ("MN-SODA", 1.0, [("RM-SODA", 0.2), ("IH-SELAI", 0.035)]),
    ("MN-TEH", 1.0, [("RM-TEH", 0.015), ("IH-GULACAIR", 0.025)]),
    ("MN-MILKTEA", 1.0, [("RM-TEH", 0.015), ("RM-SUSU", 0.12), ("IH-GULACAIR", 0.02)]),
    ("MN-RB-CHICKEN", 1.0, [("RM-BERAS", 0.15), ("RM-AYAM", 0.12), ("RM-TELUR", 1.0), ("RM-MATAH", 0.04)]),
    ("MN-RB-BEEF-M", 1.0, [("RM-BERAS", 0.15), ("RM-SAPI", 0.10), ("RM-TELUR", 1.0), ("RM-MATAH", 0.04)]),
    ("MN-RB-BEEF-Y", 1.0, [("RM-BERAS", 0.15), ("RM-SAPI", 0.10), ("RM-TELUR", 1.0)]),
    ("MN-RB-SAUSAGE", 1.0, [("RM-BERAS", 0.15), ("RM-SOSIS", 0.10), ("RM-TELUR", 1.0)]),
    ("MN-NASIGILA", 1.0, [("RM-BERAS", 0.15), ("RM-SOSIS", 0.06), ("RM-TELUR", 1.0)]),
    ("MN-MINYEMEK", 1.0, [("RM-MIE", 1.0), ("RM-TELUR", 1.0)]),
    ("MN-ROTIBAKAR", 1.0, [("RM-ROTI", 1.0)]),
    ("MN-TAHUTUNA", 1.0, [("RM-TAHUTUNA", 1.0)]),
    ("MN-KENTANG", 1.0, [("RM-KENTANG", 0.18)]),
    ("MN-OMELET", 1.0, [("RM-MIE", 1.0), ("RM-TELUR", 2.0)]),
    ("MN-DONAT", 1.0, [("RM-DONAT", 2.0)]),
]

REORDERING_RULES = [
    ("RM-SUSU", 12.0, 24.0),
    ("RM-KOP-ESP", 1.0, 3.0),
    ("RM-KOP-ROB", 1.0, 2.0),
    ("RM-BERAS", 5.0, 15.0),
    ("RM-AYAM", 3.0, 6.0),
    ("RM-SAPI", 1.5, 3.0),
]

SAMPLE_POS_ORDERS = [
    ("Tunai (Cash)", [("MN-CREAMY", 2), ("MN-RB-CHICKEN", 1), ("MN-KENTANG", 1)]),
    ("QRIS / Transfer Bank", [("MN-BROWN", 1), ("MN-HAZELNUT", 1), ("MN-RB-BEEF-Y", 1), ("MN-DONAT", 1)]),
    ("Tunai (Cash)", [("MN-CREAMY", 3), ("MN-RB-CHICKEN", 2), ("MN-YAKULT", 1)]),
]
