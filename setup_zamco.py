"""Idempotent setup & verification runner for Kedai Kopi ZAMCO, Malang (Odoo 18)."""

import argparse
import getpass
import os
from datetime import date

from odoo_client import OdooClient
from zamco_data import (
    COMPANY_INFO,
    INHOUSE_BOMS,
    INHOUSE_ITEMS,
    MENU_BOMS,
    MENUS,
    MODULES,
    POS_CATEGORIES,
    PRODUCT_CATEGORIES,
    RAW_MATERIALS,
    REORDERING_RULES,
    SAMPLE_POS_ORDERS,
    VENDORS_AND_CUSTOMERS,
)


def install_modules(client: OdooClient) -> None:
    mods = client.kw(
        "ir.module.module",
        "search_read",
        [[["name", "in", MODULES]]],
        {"fields": ["id", "name", "state"]},
    )
    to_install = [m["id"] for m in mods if m["state"] != "installed"]
    if to_install:
        print("Installing modules:", [m["name"] for m in mods if m["state"] != "installed"])
        client.kw("ir.module.module", "button_immediate_install", [to_install])
    else:
        print("All 6 modules already installed.")


def configure_company_and_warehouse(client: OdooClient) -> dict:
    country_id = client.find_id("res.country", [["code", "=", "ID"]])
    state_id = (
        client.find_id("res.country.state", [["country_id", "=", country_id], ["name", "ilike", "Jawa Timur"]])
        if country_id
        else False
    )
    idr_ids = client.kw("res.currency", "search", [[["name", "=", "IDR"]]], {"context": {"active_test": False}, "limit": 1})
    if idr_ids:
        client.kw("res.currency", "write", [idr_ids, {"active": True}])
    comp_vals = {**COMPANY_INFO, "country_id": country_id, "state_id": state_id}
    if idr_ids and client.kw("account.move.line", "search_count", [[]]) == 0:
        comp_vals["currency_id"] = idr_ids[0]
    client.kw("res.company", "write", [[1], comp_vals])

    cfg_id = client.kw("res.config.settings", "create", [{"group_uom": True, "group_stock_multi_locations": True}])
    client.kw("res.config.settings", "execute", [[cfg_id]])

    wh = client.kw("stock.warehouse", "search_read", [[]], {"fields": ["id", "lot_stock_id"], "limit": 1})[0]
    wh_id = wh["id"]
    main_loc_id = wh["lot_stock_id"][0]

    client.kw("stock.warehouse", "write", [[wh_id], {"name": "Gudang ZAMCO Malang", "code": "ZMC"}])
    client.kw("stock.location", "write", [[main_loc_id], {"name": "Gudang Utama"}])
    bar_loc_id, _ = client.get_or_create(
        "stock.location",
        [["name", "=", "Area Bar"], ["location_id", "=", main_loc_id]],
        {"name": "Area Bar", "location_id": main_loc_id, "usage": "internal"},
    )
    dapur_loc_id, _ = client.get_or_create(
        "stock.location",
        [["name", "=", "Area Dapur"], ["location_id", "=", main_loc_id]],
        {"name": "Area Dapur", "location_id": main_loc_id, "usage": "internal"},
    )

    vol_cat_id = client.find_id("uom.category", [["name", "=", "Volume"]])
    client.get_or_create(
        "uom.uom",
        [["name", "=", "Karton (12 L)"]],
        {
            "name": "Karton (12 L)",
            "category_id": vol_cat_id,
            "uom_type": "bigger",
            "factor_inv": 12.0,
            "rounding": 0.01,
        },
    )

    for p in VENDORS_AND_CUSTOMERS:
        client.get_or_create("res.partner", [["name", "=", p["name"]]], {**p, "country_id": country_id})

    for cat in PRODUCT_CATEGORIES:
        client.get_or_create("product.category", [["name", "=", cat]], {"name": cat})

    for name, seq in POS_CATEGORIES:
        client.get_or_create("pos.category", [["name", "=", name]], {"name": name, "sequence": seq})

    print(f"Warehouse & locations configured: main={main_loc_id}, bar={bar_loc_id}, dapur={dapur_loc_id}")
    return {"main_loc_id": main_loc_id, "bar_loc_id": bar_loc_id, "dapur_loc_id": dapur_loc_id}


def create_products_employees_pos(client: OdooClient) -> None:
    uoms = {
        u["name"]: u["id"]
        for u in client.kw("uom.uom", "search_read", [[["name", "in", ["Units", "L", "kg", "Karton (12 L)"]]]], {"fields": ["id", "name"]})
    }
    prod_cats = {
        c["name"]: c["id"]
        for c in client.kw("product.category", "search_read", [[]], {"fields": ["id", "name"]})
    }
    pos_cats = {
        c["name"]: c["id"]
        for c in client.kw("pos.category", "search_read", [[]], {"fields": ["id", "name"]})
    }
    partners = {
        p["name"]: p["id"]
        for p in client.kw("res.partner", "search_read", [[["supplier_rank", ">", 0]]], {"fields": ["id", "name"]})
    }

    for name, code, cat_name, uom_key, uom_po_key, std_price, vendor_name, vprice in RAW_MATERIALS:
        tmpl_id, _ = client.get_or_create(
            "product.template",
            [["default_code", "=", code]],
            {
                "name": name,
                "default_code": code,
                "type": "product",
                "categ_id": prod_cats[cat_name],
                "uom_id": uoms[uom_key],
                "uom_po_id": uoms[uom_po_key],
                "standard_price": std_price,
                "list_price": 0,
                "purchase_ok": True,
                "sale_ok": False,
                "available_in_pos": False,
                "taxes_id": [(5, 0, 0)],
                "supplier_taxes_id": [(5, 0, 0)],
            },
        )
        client.get_or_create(
            "product.supplierinfo",
            [["product_tmpl_id", "=", tmpl_id], ["partner_id", "=", partners[vendor_name]]],
            {"product_tmpl_id": tmpl_id, "partner_id": partners[vendor_name], "price": vprice, "min_qty": 1.0, "delay": 1},
        )

    for name, code, cat_name, uom_key, std_price in INHOUSE_ITEMS:
        client.get_or_create(
            "product.template",
            [["default_code", "=", code]],
            {
                "name": name,
                "default_code": code,
                "type": "product",
                "categ_id": prod_cats[cat_name],
                "uom_id": uoms[uom_key],
                "uom_po_id": uoms[uom_key],
                "standard_price": std_price,
                "list_price": 0,
                "purchase_ok": False,
                "sale_ok": False,
                "available_in_pos": False,
                "taxes_id": [(5, 0, 0)],
                "supplier_taxes_id": [(5, 0, 0)],
            },
        )

    for name, code, cat_name, pos_cat_name, list_price, std_price in MENUS:
        client.get_or_create(
            "product.template",
            [["default_code", "=", code]],
            {
                "name": name,
                "default_code": code,
                "type": "product",
                "categ_id": prod_cats[cat_name],
                "uom_id": uoms["Units"],
                "uom_po_id": uoms["Units"],
                "list_price": list_price,
                "standard_price": std_price,
                "purchase_ok": False,
                "sale_ok": True,
                "available_in_pos": True,
                "pos_categ_ids": [(6, 0, [pos_cats[pos_cat_name]])],
                "taxes_id": [(5, 0, 0)],
                "supplier_taxes_id": [(5, 0, 0)],
            },
        )

    dept_mgmt, _ = client.get_or_create("hr.department", [["name", "=", "Manajemen"]], {"name": "Manajemen"})
    dept_bar, _ = client.get_or_create("hr.department", [["name", "=", "Bar (Minuman)"]], {"name": "Bar (Minuman)"})
    dept_dapur, _ = client.get_or_create("hr.department", [["name", "=", "Dapur (Makanan)"]], {"name": "Dapur (Makanan)"})

    employees = [
        ("Anggota 1 (Pengelola ZAMCO)", dept_mgmt, "Pengelola Kafe", client.uid),
        ("Anggota 2 (Barista)", dept_bar, "Barista", None),
        ("Anggota 3 (Staf Dapur)", dept_dapur, "Staf Dapur / Cook", None),
    ]
    for name, dept_id, job, user_id in employees:
        vals = {"name": name, "department_id": dept_id, "job_title": job}
        if user_id:
            existing_emp = client.find_id("hr.employee", [["user_id", "=", user_id]])
            if existing_emp:
                client.kw("hr.employee", "write", [[existing_emp], vals])
                continue
            vals["user_id"] = user_id
        client.get_or_create("hr.employee", [["name", "=", name]], vals)

    cash_j, _ = client.get_or_create(
        "account.journal",
        [["name", "=", "Cash ZAMCO"]],
        {"name": "Cash ZAMCO", "code": "CSHZ", "type": "cash"},
    )
    bank_j = client.find_id("account.journal", [["type", "=", "bank"]])
    sale_j = client.find_id("account.journal", [["type", "=", "sale"]])
    pm_cash, _ = client.get_or_create(
        "pos.payment.method",
        [["name", "=", "Tunai (Cash)"], ["config_ids", "=", False]],
        {"name": "Tunai (Cash)", "is_cash_count": True, "journal_id": cash_j},
    )
    pm_bank, _ = client.get_or_create(
        "pos.payment.method", [["name", "=", "QRIS / Transfer Bank"]], {"name": "QRIS / Transfer Bank", "is_cash_count": False, "journal_id": bank_j}
    )
    pos_pt = client.find_id("stock.picking.type", [["name", "ilike", "POS"]]) or client.find_id(
        "stock.picking.type", [["code", "=", "outgoing"]]
    )
    client.get_or_create(
        "pos.config",
        [["name", "=", "Kasir Kedai Kopi ZAMCO"]],
        {
            "name": "Kasir Kedai Kopi ZAMCO",
            "picking_type_id": pos_pt,
            "journal_id": sale_j,
            "invoice_journal_id": sale_j,
            "payment_method_ids": [(6, 0, [pm_cash, pm_bank])],
        },
    )
    print("Master data (products, employees, POS config) ready.")


def create_boms_and_orderpoints(client: OdooClient, main_loc_id: int) -> dict:
    prods = {
        p["default_code"]: p
        for p in client.kw(
            "product.product",
            "search_read",
            [[["default_code", "!=", False]]],
            {"fields": ["id", "name", "default_code", "product_tmpl_id", "uom_id", "uom_po_id", "list_price"]},
        )
    }

    def ensure_bom(code: str, qty: float, bom_type: str, lines: list[tuple[str, float]]) -> None:
        p = prods[code]
        tmpl_id = p["product_tmpl_id"][0]
        if client.find_id("mrp.bom", [["product_tmpl_id", "=", tmpl_id]]):
            return
        bom_lines = [
            (0, 0, {"product_id": prods[c]["id"], "product_qty": q, "product_uom_id": prods[c]["uom_id"][0]})
            for c, q in lines
        ]
        client.kw(
            "mrp.bom",
            "create",
            [{"product_tmpl_id": tmpl_id, "product_qty": qty, "product_uom_id": p["uom_id"][0], "type": bom_type, "bom_line_ids": bom_lines}],
        )

    for code, qty, lines in INHOUSE_BOMS:
        ensure_bom(code, qty, "normal", lines)
    for code, qty, lines in MENU_BOMS:
        ensure_bom(code, qty, "phantom", lines)

    for code, min_q, max_q in REORDERING_RULES:
        p = prods[code]
        client.get_or_create(
            "stock.warehouse.orderpoint",
            [["product_id", "=", p["id"]], ["location_id", "=", main_loc_id]],
            {"product_id": p["id"], "location_id": main_loc_id, "product_min_qty": min_q, "product_max_qty": max_q},
        )
    print("BoMs (28) and weekly reordering rules (6) ready.")
    return prods


def run_sample_transactions(client: OdooClient, prods: dict, locs: dict) -> None:
    def validate_picking(picking_id: int) -> None:
        pk = client.kw("stock.picking", "read", [[picking_id]], {"fields": ["move_ids"]})[0]
        moves = client.kw("stock.move", "read", [pk["move_ids"]], {"fields": ["id", "product_uom_qty"]})
        for mv in moves:
            client.kw("stock.move", "write", [[mv["id"]], {"quantity": mv["product_uom_qty"], "picked": True}])
        client.kw("stock.picking", "button_validate", [[picking_id]])

    if client.kw("purchase.order", "search_count", [[]]) == 0:
        po_defs = [
            ("Outlet Susu Resmi (Supplier Susu)", [("RM-SUSU", 2.0, 216000.0, True)]),
            ("Roastery Kopi Malang (Supplier Kopi)", [("RM-KOP-ESP", 3.0, 160000.0, False), ("RM-KOP-ROB", 2.0, 110000.0, False)]),
            (
                "Supplier Buah & Bahan Minuman Segar",
                [
                    ("RM-BUAH", 5.0, 28000.0, False), ("RM-GULA", 6.0, 17500.0, False),
                    ("RM-MATCHA", 1.0, 180000.0, False), ("RM-COKLAT", 1.5, 95000.0, False),
                    ("RM-SYR-HAZ", 2.0, 95000.0, False), ("RM-YAKULT", 30.0, 2200.0, False),
                    ("RM-SODA", 6.0, 12000.0, False), ("RM-TEH", 1.0, 60000.0, False),
                ],
            ),
            (
                "Supplier Bahan Dapur & Sembako Malang",
                [
                    ("RM-BERAS", 15.0, 14500.0, False), ("RM-AYAM", 6.0, 48000.0, False),
                    ("RM-SAPI", 3.0, 115000.0, False), ("RM-SOSIS", 3.0, 65000.0, False),
                    ("RM-TELUR", 60.0, 2000.0, False), ("RM-MATAH", 2.0, 45000.0, False),
                    ("RM-MIE", 20.0, 3500.0, False), ("RM-ROTI", 15.0, 7500.0, False),
                    ("RM-KENTANG", 5.0, 34000.0, False), ("RM-TAHUTUNA", 15.0, 8500.0, False),
                    ("RM-DONAT", 30.0, 3500.0, False),
                ],
            ),
        ]
        today_str = date.today().isoformat()
        for vendor_name, items in po_defs:
            vid = client.find_id("res.partner", [["name", "=", vendor_name]])
            lines = [
                (0, 0, {
                    "product_id": prods[c]["id"],
                    "product_qty": q,
                    "product_uom": prods[c]["uom_po_id"][0] if use_po else prods[c]["uom_id"][0],
                    "price_unit": price,
                })
                for c, q, price, use_po in items
            ]
            po_id = client.kw("purchase.order", "create", [{"partner_id": vid, "order_line": lines}])
            client.kw("purchase.order", "button_confirm", [[po_id]])
            po_data = client.kw("purchase.order", "read", [[po_id]], {"fields": ["picking_ids"]})[0]
            for pid in po_data["picking_ids"]:
                validate_picking(pid)
            client.kw("purchase.order", "action_create_invoice", [[po_id]])
            inv_ids = client.kw("purchase.order", "read", [[po_id]], {"fields": ["invoice_ids"]})[0]["invoice_ids"]
            if inv_ids:
                client.kw("account.move", "write", [inv_ids, {"invoice_date": today_str}])
                client.kw("account.move", "action_post", [inv_ids])
        print("Sample Purchase Orders, Receipts, and Vendor Bills created.")

    if client.kw("mrp.production", "search_count", [[]]) == 0:
        for code, qty in [("IH-SELAI", 2.0), ("IH-GULACAIR", 3.0)]:
            p = prods[code]
            bom_id = client.find_id("mrp.bom", [["product_tmpl_id", "=", p["product_tmpl_id"][0]]])
            mo_id = client.kw("mrp.production", "create", [{"product_id": p["id"], "product_qty": qty, "product_uom_id": p["uom_id"][0], "bom_id": bom_id}])
            client.kw("mrp.production", "action_confirm", [[mo_id]])
            client.kw("mrp.production", "write", [[mo_id], {"qty_producing": qty}])
            mo = client.kw("mrp.production", "read", [[mo_id]], {"fields": ["move_raw_ids"]})[0]
            client.kw("stock.move", "write", [mo["move_raw_ids"], {"picked": True}])
            client.kw("mrp.production", "button_mark_done", [[mo_id]])
        print("Sample Manufacturing Orders completed.")

    internal_pt = client.find_id("stock.picking.type", [["code", "=", "internal"]])
    if internal_pt and client.kw("stock.picking", "search_count", [[["picking_type_id", "=", internal_pt]]]) == 0:
        transfers = [
            (
                locs["bar_loc_id"],
                "Distribusi Mingguan -> Area Bar",
                [
                    ("RM-SUSU", 12.0), ("RM-KOP-ESP", 2.0), ("RM-KOP-ROB", 1.0), ("RM-MATCHA", 0.5),
                    ("RM-COKLAT", 1.0), ("RM-SYR-HAZ", 1.0), ("RM-YAKULT", 20.0), ("RM-SODA", 4.0),
                    ("RM-TEH", 0.5), ("IH-SELAI", 1.5), ("IH-GULACAIR", 2.0),
                ],
            ),
            (
                locs["dapur_loc_id"],
                "Distribusi Mingguan -> Area Dapur",
                [
                    ("RM-BERAS", 10.0), ("RM-AYAM", 4.0), ("RM-SAPI", 2.0), ("RM-SOSIS", 2.0),
                    ("RM-TELUR", 40.0), ("RM-MATAH", 1.5), ("RM-MIE", 15.0), ("RM-ROTI", 10.0),
                    ("RM-KENTANG", 3.0), ("RM-TAHUTUNA", 10.0), ("RM-DONAT", 20.0),
                ],
            ),
        ]
        for dest, label, items in transfers:
            moves = [
                (0, 0, {
                    "name": label,
                    "product_id": prods[c]["id"],
                    "product_uom_qty": q,
                    "product_uom": prods[c]["uom_id"][0],
                    "location_id": locs["main_loc_id"],
                    "location_dest_id": dest,
                })
                for c, q in items
            ]
            pick_id = client.kw(
                "stock.picking",
                "create",
                [{"picking_type_id": internal_pt, "location_id": locs["main_loc_id"], "location_dest_id": dest, "origin": label, "move_ids": moves}],
            )
            client.kw("stock.picking", "action_confirm", [[pick_id]])
            client.kw("stock.picking", "action_assign", [[pick_id]])
            validate_picking(pick_id)
        print("Internal transfers to Area Bar & Area Dapur completed.")

    if client.kw("pos.order", "search_count", [[]]) == 0:
        pos_cfg = client.find_id("pos.config", [["name", "=", "Kasir Kedai Kopi ZAMCO"]])
        customer_id = client.find_id("res.partner", [["name", "=", "Pelanggan Walk-in ZAMCO"]])
        pms = {
            pm["name"]: pm["id"]
            for pm in client.kw("pos.payment.method", "search_read", [[["config_ids", "in", [pos_cfg]]]], {"fields": ["id", "name"]})
        }
        sess_id = client.find_id("pos.session", [["config_id", "=", pos_cfg], ["state", "!=", "closed"]])
        if not sess_id:
            sess_id = client.kw("pos.session", "create", [{"config_id": pos_cfg, "user_id": client.uid}])
        client.kw("pos.session", "set_cashbox_pos", [[sess_id], 500000.0, "Modal awal kasir"])
        client.kw("pos.session", "action_pos_session_open", [[sess_id]])
        cash_sales = 0.0
        for pm_name, items in SAMPLE_POS_ORDERS:
            total = sum(prods[c]["list_price"] * q for c, q in items)
            if pm_name == "Tunai (Cash)":
                cash_sales += total
            lines = [
                (0, 0, {
                    "product_id": prods[c]["id"],
                    "full_product_name": prods[c]["name"],
                    "qty": q,
                    "price_unit": prods[c]["list_price"],
                    "price_subtotal": prods[c]["list_price"] * q,
                    "price_subtotal_incl": prods[c]["list_price"] * q,
                })
                for c, q in items
            ]
            oid = client.kw("pos.order", "create", [{
                "session_id": sess_id, "partner_id": customer_id, "lines": lines,
                "amount_tax": 0.0, "amount_total": total, "amount_paid": total, "amount_return": 0.0,
            }])
            client.kw("pos.payment", "create", [{"pos_order_id": oid, "payment_method_id": pms[pm_name], "amount": total}])
            client.kw("pos.order", "action_pos_order_paid", [[oid]])
        client.kw("pos.session", "post_closing_cash_details", [[sess_id], 500000.0 + cash_sales])
        client.kw("pos.session", "action_pos_session_closing_control", [[sess_id]])
        print("Sample POS session & 3 POS orders completed.")


def verify_summary(client: OdooClient) -> None:
    models = [
        "res.partner", "product.template", "mrp.bom", "stock.warehouse.orderpoint",
        "purchase.order", "stock.picking", "mrp.production", "account.move",
        "pos.config", "pos.session", "pos.order", "hr.employee",
    ]
    comp = client.kw("res.company", "read", [[1]], {"fields": ["name", "city", "currency_id"]})[0]
    print(f"Company: {comp['name']} ({comp['city']}, {comp['currency_id'][1]})")
    for m in models:
        print(f"  {m}: {client.kw(m, 'search_count', [[]])}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Setup Odoo 18 for Kedai Kopi ZAMCO, Malang")
    parser.add_argument("--url", default=os.environ.get("ODOO_URL", "http://127.0.0.1:8069"))
    parser.add_argument("--db", default=os.environ.get("ODOO_DB", "project_kelompok5"))
    parser.add_argument("--user", default=os.environ.get("ODOO_USER"))
    parser.add_argument("--password", default=os.environ.get("ODOO_PASSWORD"))
    parser.add_argument("--skip-samples", action="store_true", help="Skip creating sample PO/MO/Transfer/POS data")
    parser.add_argument("--verify-only", action="store_true", help="Only print current database counts")
    args = parser.parse_args()

    user = args.user or input("Email login Odoo: ")
    password = args.password or getpass.getpass("Password Odoo: ")

    client = OdooClient(args.url, args.db, user, password)
    if args.verify_only:
        verify_summary(client)
        return

    install_modules(client)
    locs = configure_company_and_warehouse(client)
    create_products_employees_pos(client)
    prods = create_boms_and_orderpoints(client, locs["main_loc_id"])
    if not args.skip_samples:
        run_sample_transactions(client, prods, locs)
    verify_summary(client)


if __name__ == "__main__":
    main()
