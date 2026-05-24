"""
Smart Clothing Store System
pip install PyQt5 pymysql
py smart_store_app.py
"""
import faulthandler; faulthandler.enable()
import sys
import traceback
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import pymysql
import pymysql.cursors

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "0568617530",
    "database": "Smart_Clothing_Store_System",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
}

# ── THEME ────────────────────────────────────────────────────
BG       = "#0A0A0F"
SURFACE  = "#111118"
CARD     = "#16161F"
BORDER   = "#2A2A3A"
ACCENT   = "#C8A96E"
ACCENT2  = "#7B8CDE"
GREEN    = "#4CAF7D"
RED      = "#E05C5C"
TEXT     = "#F0EDE8"
MUTED    = "#6B6878"
HOVER    = "#1E1E2A"
SEL      = "#1E1C2E"

GLOBAL_SS = f"""
QMainWindow,QWidget {{ background:{BG}; color:{TEXT}; font-family:'Segoe UI'; }}
QScrollBar:vertical {{ background:{SURFACE}; width:6px; border-radius:3px; }}
QScrollBar::handle:vertical {{ background:{BORDER}; border-radius:3px; }}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{ height:0; }}
QScrollBar:horizontal {{ background:{SURFACE}; height:6px; }}
QScrollBar::handle:horizontal {{ background:{BORDER}; border-radius:3px; }}
QToolTip {{ background:{CARD}; color:{TEXT}; border:1px solid {BORDER}; padding:4px; }}
"""

def db_exec(sql, params=None, fetch=True):
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cur  = conn.cursor()
        cur.execute(sql, params or [])
        if fetch:
            raw = cur.fetchall()
            if raw and isinstance(raw[0], dict):
                cols = list(raw[0].keys())
                rows = [tuple(r.values()) for r in raw]
            else:
                cols = [d[0] for d in cur.description] if cur.description else []
                rows = raw or []
            cur.close(); conn.close()
            return rows, cols
        else:
            conn.commit()
            cur.close(); conn.close()
            return None, None
    except pymysql.Error as e:
        raise Exception(f"خطأ في قاعدة البيانات: {e}")

# ── REUSABLE WIDGETS ─────────────────────────────────────────
def make_btn(text, color=ACCENT, w=None, h=36):
    b = QPushButton(text)
    b.setCursor(Qt.PointingHandCursor)
    if w: b.setFixedWidth(w)
    b.setFixedHeight(h)
    b.setFont(QFont("Segoe UI", 9, QFont.Bold))
    b.setStyleSheet(f"""
        QPushButton {{ background:{color}; color:#0A0A0F; border:none; border-radius:8px; padding:0 16px; }}
        QPushButton:hover {{ background:{color}DD; }}
        QPushButton:pressed {{ background:{color}99; }}
        QPushButton:disabled {{ background:{BORDER}; color:{MUTED}; }}
    """)
    return b

def make_input(placeholder="", w=None):
    e = QLineEdit()
    e.setPlaceholderText(placeholder)
    if w: e.setFixedWidth(w)
    e.setFixedHeight(34)
    e.setFont(QFont("Segoe UI", 9))
    e.setStyleSheet(f"""
        QLineEdit {{ background:{SURFACE}; color:{TEXT}; border:1px solid {BORDER};
                     border-radius:7px; padding:0 10px; }}
        QLineEdit:focus {{ border:1px solid {ACCENT}; }}
    """)
    return e

def make_combo(items):
    c = QComboBox()
    c.addItems(items)
    c.setFixedHeight(34)
    c.setFont(QFont("Segoe UI", 9))
    c.setStyleSheet(f"""
        QComboBox {{ background:{SURFACE}; color:{TEXT}; border:1px solid {BORDER};
                     border-radius:7px; padding:0 10px; }}
        QComboBox:focus {{ border:1px solid {ACCENT}; }}
        QComboBox QAbstractItemView {{ background:{CARD}; color:{TEXT}; border:1px solid {BORDER}; }}
        QComboBox::drop-down {{ border:none; width:24px; }}
    """)
    return c

def make_table():
    t = QTableWidget()
    t.setAlternatingRowColors(True)
    t.setSelectionBehavior(QTableWidget.SelectRows)
    t.setEditTriggers(QTableWidget.NoEditTriggers)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.verticalHeader().setVisible(False)
    t.setShowGrid(False)
    t.setFont(QFont("Segoe UI", 9))
    t.setStyleSheet(f"""
        QTableWidget {{ background:{CARD}; alternate-background-color:{SURFACE};
                        color:{TEXT}; border:1px solid {BORDER}; border-radius:10px;
                        outline:none; gridline-color:{BORDER}; }}
        QTableWidget::item {{ padding:10px 14px; border-bottom:1px solid {BORDER}; }}
        QTableWidget::item:selected {{ background:{SEL}; color:{ACCENT}; }}
        QHeaderView::section {{ background:{SURFACE}; color:{MUTED}; border:none;
                                 border-bottom:1px solid {BORDER}; padding:10px 14px;
                                 font-weight:bold; font-size:10px; text-transform:uppercase; }}
    """)
    return t

def fill_table(tbl, rows, cols):
    tbl.clearContents()
    tbl.setColumnCount(len(cols))
    tbl.setHorizontalHeaderLabels(cols)
    tbl.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            item = QTableWidgetItem(str(val) if val is not None else "—")
            item.setTextAlignment(Qt.AlignCenter)
            tbl.setItem(r, c, item)

def section_label(text):
    l = QLabel(text)
    l.setFont(QFont("Segoe UI", 11, QFont.Bold))
    l.setStyleSheet(f"color:{ACCENT}; padding:4px 0;")
    return l

def card_widget(widget):
    f = QFrame()
    f.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
    l = QVBoxLayout(f)
    l.setContentsMargins(16,14,16,14)
    l.addWidget(widget)
    return f

def msg_ok(parent, text):
    QMessageBox.information(parent, "✅ نجاح", text)

def msg_err(parent, text):
    QMessageBox.critical(parent, "❌ خطأ", text)

def confirm(parent, text):
    r = QMessageBox.question(parent, "تأكيد", text,
        QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
    return r == QMessageBox.Yes

# ═══════════════════════════════════════════════════════
# PAGES
# ═══════════════════════════════════════════════════════

# ── 1. DASHBOARD ────────────────────────────────────────
class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(f"background:{BG};")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28)
        lay.setSpacing(24)

        title = QLabel("لوحة التحكم")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet(f"color:{TEXT};")
        title.setAlignment(Qt.AlignRight)
        lay.addWidget(title)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)
        self.stat_cards = {}
        stats = [
            ("👥","العملاء","SELECT COUNT(*) FROM customer",ACCENT2),
            ("🧑‍💼","الموظفون","SELECT COUNT(*) FROM employee",ACCENT),
            ("📦","المنتجات","SELECT COUNT(*) FROM product",GREEN),
            ("🚚","الموردون","SELECT COUNT(*) FROM supplier","#E0885C"),
            ("💰","إجمالي المبيعات","SELECT COALESCE(SUM(totalamount),0) FROM salesInvoice","#E05C8C"),
        ]
        for icon, label, query, color in stats:
            card = self._stat_card(icon, label, query, color)
            cards_row.addWidget(card)
        lay.addLayout(cards_row)

        low_lbl = section_label("⚠️  منتجات بمخزون منخفض")
        low_lbl.setAlignment(Qt.AlignRight)
        lay.addWidget(low_lbl)
        self.low_tbl = make_table()
        lay.addWidget(self.low_tbl)
        QTimer.singleShot(200, self.refresh)

    def _stat_card(self, icon, label, query, color):
        f = QFrame()
        f.setStyleSheet(f"""QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:14px;}} """)
        f.setFixedHeight(110)
        v = QVBoxLayout(f)
        v.setContentsMargins(18,14,18,14)
        top = QHBoxLayout()
        ico = QLabel(icon); ico.setFont(QFont("Segoe UI",22))
        val = QLabel("…"); val.setFont(QFont("Segoe UI",26,QFont.Bold))
        val.setStyleSheet(f"color:{color};")
        top.addWidget(val); top.addStretch(); top.addWidget(ico)
        lbl = QLabel(label); lbl.setFont(QFont("Segoe UI",10))
        lbl.setStyleSheet(f"color:{MUTED};")
        lbl.setAlignment(Qt.AlignRight)
        v.addLayout(top); v.addWidget(lbl)
        f._val = val; f._query = query
        self.stat_cards[label] = f
        return f

    def refresh(self):
        for label, card in self.stat_cards.items():
            try:
                rows, _ = db_exec(card._query)
                v = rows[0][0] if rows else 0
                card._val.setText(f"{v:,.0f}" if isinstance(v, float) else str(v))
            except: card._val.setText("—")
        try:
            rows, cols = db_exec("""
                SELECT p.p_name AS المنتج, pv.color AS اللون, pv.size AS الحجم,
                       pv.quntity AS الكمية, pv.min_stok_level AS 'الحد الأدنى'
                FROM productVariant pv JOIN product p ON pv.product_id=p.id
                WHERE pv.quntity <= pv.min_stok_level ORDER BY pv.quntity""")
            fill_table(self.low_tbl, rows, cols)
        except: pass

# ── 2. EMPLOYEES ────────────────────────────────────────
class EmployeesPage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)

        hdr = QHBoxLayout()
        t = QLabel("الموظفون"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};")
        hdr.addStretch(); hdr.addWidget(t)
        lay.addLayout(hdr)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة موظف جديد"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.f_fname = make_input("الاسم الأول")
        self.f_lname = make_input("اسم العائلة")
        self.f_phone = make_input("رقم الهاتف")
        self.f_email = make_input("البريد الإلكتروني")
        for w in [self.f_fname,self.f_lname,self.f_phone,self.f_email]:
            row1.addWidget(w)
        row2 = QHBoxLayout(); row2.setSpacing(10)
        self.f_role  = make_combo(["Manager","Cashier","Seller"])
        self.f_id    = make_input("رقم الهوية (9 أرقام)")
        self.f_hire  = make_input("تاريخ التوظيف (YYYY-MM-DD)")
        self.f_sal   = make_input("الراتب")
        self.f_hours = make_input("ساعات العمل")
        for w in [self.f_role,self.f_id,self.f_hire,self.f_sal,self.f_hours]:
            row2.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_emp)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(row2); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        act_row = QHBoxLayout(); act_row.setSpacing(10)
        self.edit_id   = make_input("رقم الموظف للتعديل", 160)
        self.edit_field= make_combo(["salary","phone","working_hours","TheRole"])
        self.edit_val  = make_input("القيمة الجديدة", 160)
        upd_btn = make_btn("✏️ تعديل", ACCENT2, 110)
        upd_btn.clicked.connect(self.update_emp)
        self.del_id = make_input("رقم الموظف للحذف", 160)
        del_btn = make_btn("🗑 حذف", RED, 100)
        del_btn.clicked.connect(self.delete_emp)
        act_row.addStretch()
        for w in [self.del_id,del_btn,QLabel(" "),self.edit_id,self.edit_field,self.edit_val,upd_btn]:
            if isinstance(w,QLabel): w.setStyleSheet(f"color:{BORDER};")
            act_row.addWidget(w)
        lay.addLayout(act_row)

        self.tbl = make_table()
        lay.addWidget(self.tbl)
        QTimer.singleShot(200, self.load)

    def load(self):
        try:
            rows,cols = db_exec("SELECT id,first_name,last_name,phone,email,TheRole,salary,working_hours FROM employee ORDER BY id")
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def add_emp(self):
        try:
            db_exec("""INSERT INTO employee (first_name,last_name,phone,email,TheRole,Id_number,hire_date,salary,working_hours)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    [self.f_fname.text(),self.f_lname.text(),self.f_phone.text(),
                     self.f_email.text(),self.f_role.currentText(),self.f_id.text(),
                     self.f_hire.text(),float(self.f_sal.text() or 0),
                     int(self.f_hours.text() or 0)], fetch=False)
            msg_ok(self,"تمت إضافة الموظف بنجاح ✅")
            for w in [self.f_fname,self.f_lname,self.f_phone,self.f_email,self.f_id,self.f_hire,self.f_sal,self.f_hours]:
                w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

    def update_emp(self):
        eid = self.edit_id.text().strip()
        field = self.edit_field.currentText()
        val = self.edit_val.text().strip()
        if not eid or not val: return msg_err(self,"أدخل رقم الموظف والقيمة")
        if not confirm(self, f"تعديل {field} للموظف #{eid}؟"): return
        try:
            db_exec(f"UPDATE employee SET {field}=%s WHERE id=%s", [val, eid], fetch=False)
            msg_ok(self,"تم التعديل ✅"); self.load()
        except Exception as e: msg_err(self, str(e))

    def delete_emp(self):
        eid = self.del_id.text().strip()
        if not eid: return msg_err(self,"أدخل رقم الموظف")
        if not confirm(self, f"حذف الموظف #{eid} وكل فواتيره؟"): return
        try:
            db_exec("DELETE FROM salesltem WHERE salesInvoice_id IN (SELECT id FROM salesInvoice WHERE employee_id=%s)",[eid],fetch=False)
            db_exec("DELETE FROM salesInvoice WHERE employee_id=%s",[eid],fetch=False)
            db_exec("DELETE FROM employee WHERE id=%s",[eid],fetch=False)
            msg_ok(self,"تم الحذف ✅"); self.load()
        except Exception as e: msg_err(self, str(e))

# ── 3. CUSTOMERS ────────────────────────────────────────
class CustomersPage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("العملاء"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة عميل جديد"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.c_name  = make_input("الاسم الكامل")
        self.c_phone = make_input("رقم الهاتف")
        self.c_city  = make_input("المدينة")
        self.c_street= make_input("الشارع")
        self.c_state = make_combo(["Regula","VIP"])
        self.c_date  = make_input("تاريخ الانضمام (YYYY-MM-DD)")
        for w in [self.c_name,self.c_phone,self.c_city,self.c_street,self.c_state,self.c_date]:
            row1.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_cust)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        act = QHBoxLayout(); act.setSpacing(10)
        self.search = make_input("🔍 بحث باسم العميل أو المدينة", 220)
        self.search.textChanged.connect(self.load)
        self.del_id = make_input("رقم العميل للحذف", 160)
        del_btn = make_btn("🗑 حذف", RED, 100)
        del_btn.clicked.connect(self.delete_cust)
        act.addWidget(del_btn); act.addWidget(self.del_id); act.addStretch(); act.addWidget(self.search)
        lay.addLayout(act)

        self.tbl = make_table()
        lay.addWidget(self.tbl)
        QTimer.singleShot(200, self.load)

    def load(self):
        q = self.search.text().strip()
        try:
            if q:
                rows,cols = db_exec("SELECT * FROM customer WHERE c_name LIKE %s OR city LIKE %s ORDER BY id",[f"%{q}%",f"%{q}%"])
            else:
                rows,cols = db_exec("SELECT * FROM customer ORDER BY id")
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def add_cust(self):
        try:
            db_exec("INSERT INTO customer (c_name,phone,city,street,state,created_at) VALUES (%s,%s,%s,%s,%s,%s)",
                    [self.c_name.text(),self.c_phone.text(),self.c_city.text(),
                     self.c_street.text(),self.c_state.currentText(),self.c_date.text()],fetch=False)
            msg_ok(self,"تمت الإضافة ✅")
            for w in [self.c_name,self.c_phone,self.c_city,self.c_street,self.c_date]: w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

    def delete_cust(self):
        cid = self.del_id.text().strip()
        if not cid: return msg_err(self,"أدخل رقم العميل")
        if not confirm(self, f"حذف العميل #{cid}؟"): return
        try:
            db_exec("DELETE FROM salesltem WHERE salesInvoice_id IN (SELECT id FROM salesInvoice WHERE customer_id=%s)",[cid],fetch=False)
            db_exec("DELETE FROM salesInvoice WHERE customer_id=%s",[cid],fetch=False)
            db_exec("DELETE FROM customer WHERE id=%s",[cid],fetch=False)
            msg_ok(self,"تم الحذف ✅"); self.load()
        except Exception as e: msg_err(self, str(e))

# ── 4. PRODUCTS ─────────────────────────────────────────
class ProductsPage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("المنتجات"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة منتج جديد"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.p_name  = make_input("اسم المنتج")
        self.p_brand = make_input("الماركة")
        self.p_gender= make_combo(["M","F","U"])
        self.p_cat   = make_input("رقم الفئة (1-10)")
        self.p_desc  = make_input("الوصف")
        for w in [self.p_name,self.p_brand,self.p_gender,self.p_cat,self.p_desc]:
            row1.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_prod)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        act = QHBoxLayout(); act.setSpacing(10)
        self.del_id = make_input("رقم المنتج للحذف", 160)
        del_btn = make_btn("🗑 حذف المنتج وكل متغيراته", RED, 220)
        del_btn.clicked.connect(self.delete_prod)
        act.addWidget(del_btn); act.addWidget(self.del_id); act.addStretch()
        lay.addLayout(act)

        tabs = QTabWidget()
        tabs.setStyleSheet(f"""
            QTabWidget::pane {{background:{CARD};border:1px solid {BORDER};border-radius:10px;}}
            QTabBar::tab {{background:{SURFACE};color:{MUTED};padding:8px 20px;border-radius:7px 7px 0 0;margin-right:4px;}}
            QTabBar::tab:selected {{background:{CARD};color:{ACCENT};font-weight:bold;}}
        """)
        self.tbl_prod = make_table()
        self.tbl_var  = make_table()
        tabs.addTab(self.tbl_prod,"المنتجات")
        tabs.addTab(self.tbl_var, "متغيرات المنتجات")
        lay.addWidget(tabs)
        QTimer.singleShot(200, self.load)

    def load(self):
        try:
            rows,cols = db_exec("""SELECT p.id,p.p_name AS المنتج,p.brand AS الماركة,
                p.gender AS الجنس,c.c_name AS الفئة,p.description AS الوصف
                FROM product p JOIN categorie c ON c.id=p.categorie_id ORDER BY p.id""")
            fill_table(self.tbl_prod, rows, cols)
            rows2,cols2 = db_exec("""SELECT pv.id,p.p_name AS المنتج,pv.color AS اللون,
                pv.size AS الحجم,pv.quntity AS الكمية,pv.cost_price AS 'سعر التكلفة',
                pv.selling_price AS 'سعر البيع',pv.min_stok_level AS 'الحد الأدنى',pv.barcode
                FROM productVariant pv JOIN product p ON p.id=pv.product_id ORDER BY pv.id""")
            fill_table(self.tbl_var, rows2, cols2)
        except Exception as e: msg_err(self, str(e))

    def add_prod(self):
        try:
            db_exec("INSERT INTO product (p_name,brand,gender,categorie_id,description) VALUES (%s,%s,%s,%s,%s)",
                    [self.p_name.text(),self.p_brand.text(),self.p_gender.currentText(),
                     int(self.p_cat.text() or 1),self.p_desc.text()],fetch=False)
            msg_ok(self,"تمت الإضافة ✅")
            for w in [self.p_name,self.p_brand,self.p_cat,self.p_desc]: w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

    def delete_prod(self):
        pid = self.del_id.text().strip()
        if not pid: return msg_err(self,"أدخل رقم المنتج")
        if not confirm(self, f"حذف المنتج #{pid} وكل متغيراته؟"): return
        try:
            db_exec("DELETE FROM salesltem WHERE productVariant_id IN (SELECT id FROM productVariant WHERE product_id=%s)",[pid],fetch=False)
            db_exec("DELETE FROM purchaseItem WHERE product_id=%s",[pid],fetch=False)
            db_exec("DELETE FROM productVariant WHERE product_id=%s",[pid],fetch=False)
            db_exec("DELETE FROM product WHERE id=%s",[pid],fetch=False)
            msg_ok(self,"تم الحذف ✅"); self.load()
        except Exception as e: msg_err(self, str(e))

# ── 5. SUPPLIERS ────────────────────────────────────────
class SuppliersPage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("الموردون"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة مورد جديد"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.s_name  = make_input("اسم المورد")
        self.s_phone = make_input("رقم الهاتف")
        self.s_email = make_input("البريد الإلكتروني")
        self.s_addr  = make_input("العنوان")
        self.s_date  = make_input("تاريخ التعاقد (YYYY-MM-DD)")
        for w in [self.s_name,self.s_phone,self.s_email,self.s_addr,self.s_date]:
            row1.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_sup)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        act = QHBoxLayout(); act.setSpacing(10)
        self.del_id = make_input("رقم المورد للحذف", 160)
        del_btn = make_btn("🗑 حذف", RED, 100)
        del_btn.clicked.connect(self.delete_sup)
        act.addWidget(del_btn); act.addWidget(self.del_id); act.addStretch()
        lay.addLayout(act)

        self.tbl = make_table()
        lay.addWidget(self.tbl)
        QTimer.singleShot(200, self.load)

    def load(self):
        try:
            rows,cols = db_exec("SELECT * FROM supplier ORDER BY id")
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def add_sup(self):
        try:
            db_exec("INSERT INTO supplier (name,phone,email,address,created_at) VALUES (%s,%s,%s,%s,%s)",
                    [self.s_name.text(),self.s_phone.text(),self.s_email.text(),
                     self.s_addr.text(),self.s_date.text()],fetch=False)
            msg_ok(self,"تمت الإضافة ✅")
            for w in [self.s_name,self.s_phone,self.s_email,self.s_addr,self.s_date]: w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

    def delete_sup(self):
        sid = self.del_id.text().strip()
        if not sid: return msg_err(self,"أدخل رقم المورد")
        if not confirm(self, f"حذف المورد #{sid}؟"): return
        try:
            db_exec("DELETE FROM supplier WHERE id=%s",[sid],fetch=False)
            msg_ok(self,"تم الحذف ✅"); self.load()
        except Exception as e: msg_err(self, str(e))

# ── 6. SALES INVOICES ───────────────────────────────────
class SalesInvoicePage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("فواتير المبيعات"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة فاتورة مبيعات"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.si_date   = make_input("التاريخ (YYYY-MM-DD)")
        self.si_cust   = make_input("رقم العميل")
        self.si_emp    = make_input("رقم الموظف")
        self.si_disc   = make_input("الخصم %")
        self.si_total  = make_input("الإجمالي")
        self.si_pay    = make_combo(["Cash","Credit Card","Bank Transfer"])
        for w in [self.si_date,self.si_cust,self.si_emp,self.si_disc,self.si_total,self.si_pay]:
            row1.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_inv)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        filt = QHBoxLayout(); filt.setSpacing(10)
        self.f_year = make_input("فلتر بالسنة (مثال: 2023)", 200)
        self.f_year.textChanged.connect(self.load)
        filt.addStretch(); filt.addWidget(self.f_year)
        lay.addLayout(filt)

        self.tbl = make_table()
        lay.addWidget(self.tbl)
        QTimer.singleShot(200, self.load)

    def load(self):
        yr = self.f_year.text().strip()
        try:
            if yr:
                rows,cols = db_exec("""SELECT si.id,si.date_s,c.c_name,
                    CONCAT(e.first_name,' ',e.last_name) AS الموظف,
                    si.discount,si.totalamount,si.payment_method
                    FROM salesInvoice si JOIN customer c ON c.id=si.customer_id
                    JOIN employee e ON e.id=si.employee_id
                    WHERE si.date_s LIKE %s ORDER BY si.date_s DESC""",[f"{yr}%"])
            else:
                rows,cols = db_exec("""SELECT si.id,si.date_s,c.c_name,
                    CONCAT(e.first_name,' ',e.last_name) AS الموظف,
                    si.discount,si.totalamount,si.payment_method
                    FROM salesInvoice si JOIN customer c ON c.id=si.customer_id
                    JOIN employee e ON e.id=si.employee_id
                    ORDER BY si.date_s DESC""")
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def add_inv(self):
        try:
            db_exec("""INSERT INTO salesInvoice (date_s,customer_id,employee_id,discount,totalamount,payment_method)
                        VALUES (%s,%s,%s,%s,%s,%s)""",
                    [self.si_date.text(),int(self.si_cust.text()),int(self.si_emp.text()),
                     float(self.si_disc.text() or 0),float(self.si_total.text()),
                     self.si_pay.currentText()],fetch=False)
            msg_ok(self,"تمت الإضافة ✅")
            for w in [self.si_date,self.si_cust,self.si_emp,self.si_disc,self.si_total]: w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

# ── 7. PURCHASE INVOICES ────────────────────────────────
class PurchaseInvoicePage(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("فواتير المشتريات"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        form_card = QFrame()
        form_card.setStyleSheet(f"QFrame{{background:{CARD};border:1px solid {BORDER};border-radius:12px;}}")
        fl = QVBoxLayout(form_card); fl.setContentsMargins(18,14,18,14); fl.setSpacing(10)
        fl.addWidget(section_label("➕ إضافة فاتورة مشتريات"))
        row1 = QHBoxLayout(); row1.setSpacing(10)
        self.pi_sup   = make_input("رقم المورد")
        self.pi_date  = make_input("التاريخ (YYYY-MM-DD)")
        self.pi_emp   = make_input("رقم الموظف")
        self.pi_total = make_input("الإجمالي")
        for w in [self.pi_sup,self.pi_date,self.pi_emp,self.pi_total]:
            row1.addWidget(w)
        btn_row = QHBoxLayout()
        add_btn = make_btn("➕ إضافة", GREEN, 130)
        add_btn.clicked.connect(self.add_inv)
        btn_row.addStretch(); btn_row.addWidget(add_btn)
        fl.addLayout(row1); fl.addLayout(btn_row)
        lay.addWidget(form_card)

        self.tbl = make_table()
        lay.addWidget(self.tbl)
        QTimer.singleShot(200, self.load)

    def load(self):
        try:
            rows,cols = db_exec("""SELECT pi.id,pi.get_date,s.name AS المورد,
                CONCAT(e.first_name,' ',e.last_name) AS الموظف, pi.total_amount
                FROM purchaseinvoice pi JOIN supplier s ON s.id=pi.supplier_id
                JOIN employee e ON e.id=pi.employee_id ORDER BY pi.get_date DESC""")
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

    def add_inv(self):
        try:
            db_exec("INSERT INTO purchaseinvoice (supplier_id,get_date,employee_id,total_amount) VALUES (%s,%s,%s,%s)",
                    [int(self.pi_sup.text()),self.pi_date.text(),
                     int(self.pi_emp.text()),float(self.pi_total.text())],fetch=False)
            msg_ok(self,"تمت الإضافة ✅")
            for w in [self.pi_sup,self.pi_date,self.pi_emp,self.pi_total]: w.clear()
            self.load()
        except Exception as e: msg_err(self, str(e))

# ── 8. REPORTS ──────────────────────────────────────────
class ReportsPage(QWidget):
    REPORTS = [
        ("🏆 أكثر المنتجات مبيعاً",
         """SELECT p.p_name AS المنتج,p.brand AS الماركة,
            SUM(st.quntity) AS 'الكمية المباعة',SUM(st.total_price) AS 'إجمالي الإيرادات'
            FROM salesltem st JOIN productVariant pv ON st.productVariant_id=pv.id
            JOIN product p ON pv.product_id=p.id
            GROUP BY p.id ORDER BY SUM(st.total_price) DESC"""),
        ("👑 أكثر العملاء شراءً",
         """SELECT c.id,c.c_name AS العميل,c.city AS المدينة,
            SUM(st.quntity) AS 'إجمالي المشتريات',SUM(si.totalamount) AS 'إجمالي الإنفاق'
            FROM customer c JOIN salesInvoice si ON c.id=si.customer_id
            JOIN salesltem st ON si.id=st.salesInvoice_id
            GROUP BY c.id ORDER BY SUM(st.quntity) DESC"""),
        ("⭐ أداء الموظفين",
         """SELECT CONCAT(e.first_name,' ',e.last_name) AS الموظف,e.TheRole AS الدور,
            COUNT(si.id) AS 'عدد الفواتير',COALESCE(SUM(si.totalamount),0) AS 'إجمالي المبيعات'
            FROM employee e LEFT JOIN salesInvoice si ON si.employee_id=e.id
            GROUP BY e.id ORDER BY SUM(si.totalamount) DESC"""),
        ("💰 مقارنة المبيعات والمشتريات",
         """SELECT (SELECT SUM(total_amount) FROM purchaseinvoice) AS 'إجمالي المشتريات',
            (SELECT SUM(totalamount) FROM salesInvoice) AS 'إجمالي المبيعات',
            (SELECT SUM(totalamount) FROM salesInvoice)-(SELECT SUM(total_amount) FROM purchaseinvoice) AS 'صافي الربح'"""),
        ("📦 كميات الشراء لكل مورد",
         """SELECT s.name AS المورد,SUM(pt.quntity) AS 'إجمالي الكميات'
            FROM supplier s JOIN purchaseinvoice pi ON s.id=pi.supplier_id
            JOIN purchaseItem pt ON pt.purchaselnvoice_id=pi.id GROUP BY s.name"""),
        ("💡 ربح كل وحدة مباعة",
         """SELECT p.p_name AS المنتج,pv.color AS اللون,pv.size AS الحجم,
            pv.selling_price AS 'سعر البيع',pv.cost_price AS 'سعر التكلفة',
            (pv.selling_price-pv.cost_price) AS 'ربح الوحدة'
            FROM salesltem st JOIN productVariant pv ON st.productVariant_id=pv.id
            JOIN product p ON pv.product_id=p.id
            ORDER BY (pv.selling_price-pv.cost_price) DESC"""),
    ]
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(32,28,32,28); lay.setSpacing(18)
        t = QLabel("التقارير"); t.setFont(QFont("Segoe UI",18,QFont.Bold))
        t.setStyleSheet(f"color:{TEXT};"); t.setAlignment(Qt.AlignRight)
        lay.addWidget(t)

        btns = QHBoxLayout(); btns.setSpacing(10)
        btns.addStretch()
        for i,(label,_) in enumerate(self.REPORTS):
            b = make_btn(label, ACCENT2 if i%2==0 else ACCENT, h=34)
            b.clicked.connect(lambda _,idx=i: self.run(idx))
            btns.addWidget(b)
        lay.addLayout(btns)

        self.tbl = make_table()
        lay.addWidget(self.tbl)

    def run(self, idx):
        try:
            rows,cols = db_exec(self.REPORTS[idx][1])
            fill_table(self.tbl, rows, cols)
        except Exception as e: msg_err(self, str(e))

# ═══════════════════════════════════════════════════════
# SIDEBAR BUTTON
# ═══════════════════════════════════════════════════════
class NavBtn(QPushButton):
    def __init__(self, icon, text):
        super().__init__(f"  {icon}  {text}")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(46)
        self.setFont(QFont("Segoe UI", 10))
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet(f"""
            QPushButton {{ background:transparent; color:{MUTED}; border:none;
                           border-radius:10px; padding:0 16px; text-align:right; }}
            QPushButton:hover {{ background:{HOVER}; color:{TEXT}; }}
            QPushButton:checked {{ background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {ACCENT}22, stop:1 {ACCENT}08);
                color:{ACCENT}; font-weight:bold;
                border-left:3px solid {ACCENT}; }}
        """)

# ═══════════════════════════════════════════════════════
# MAIN WINDOW
# ═══════════════════════════════════════════════════════
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Clothing Store")
        self.setMinimumSize(1200,720)
        self.resize(1440,860)
        self.setStyleSheet(GLOBAL_SS)
        self._build()

    def _build(self):
        root = QWidget(); self.setCentralWidget(root)
        hl = QHBoxLayout(root); hl.setContentsMargins(0,0,0,0); hl.setSpacing(0)

        sb = QWidget(); sb.setFixedWidth(240)
        sb.setStyleSheet(f"background:{SURFACE}; border-right:1px solid {BORDER};")
        sv = QVBoxLayout(sb); sv.setContentsMargins(12,20,12,20); sv.setSpacing(4)

        logo_frame = QFrame()
        logo_frame.setStyleSheet(f"background:transparent; border:none;")
        lf = QVBoxLayout(logo_frame); lf.setContentsMargins(12,0,12,16)
        l1 = QLabel("Smart Store"); l1.setFont(QFont("Segoe UI",15,QFont.Bold))
        l1.setStyleSheet(f"color:{ACCENT};"); l1.setAlignment(Qt.AlignRight)
        l2 = QLabel("نظام إدارة المتجر"); l2.setFont(QFont("Segoe UI",8))
        l2.setStyleSheet(f"color:{MUTED};"); l2.setAlignment(Qt.AlignRight)
        lf.addWidget(l1); lf.addWidget(l2)
        sv.addWidget(logo_frame)

        sep = QFrame(); sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color:{BORDER}; margin:0 4px 12px 4px;")
        sv.addWidget(sep)

        pages_data = [
            ("🏠","لوحة التحكم", DashboardPage),
            ("📦","المنتجات",    ProductsPage),
            ("👥","العملاء",     CustomersPage),
            ("🧑‍💼","الموظفون",  EmployeesPage),
            ("🚚","الموردون",    SuppliersPage),
            ("📄","فواتير البيع",SalesInvoicePage),
            ("📋","فواتير الشراء",PurchaseInvoicePage),
            ("📊","التقارير",    ReportsPage),
        ]

        self.stack = QStackedWidget()
        self.nav_btns = []
        self._pages = []

        for icon,name,PageClass in pages_data:
            btn = NavBtn(icon, name)
            btn.clicked.connect(lambda _,i=len(self._pages): self._switch(i))
            sv.addWidget(btn)
            self.nav_btns.append(btn)
            self._pages.append(PageClass())
            self.stack.addWidget(self._pages[-1])

        sv.addStretch()

        ver = QLabel("v2.0 — Smart Store"); ver.setFont(QFont("Segoe UI",7))
        ver.setStyleSheet(f"color:{MUTED};"); ver.setAlignment(Qt.AlignCenter)
        sv.addWidget(ver)

        scroll = QScrollArea(); scroll.setWidget(sb)
        scroll.setFixedWidth(240); scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"background:{SURFACE}; border:none;")

        hl.addWidget(scroll)
        hl.addWidget(self.stack)
        self._switch(0)

    def _switch(self, idx):
        for i,b in enumerate(self.nav_btns): b.setChecked(i==idx)
        self.stack.setCurrentIndex(idx)

def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    app.setStyle("Fusion")
    pal = QPalette()
    for role,color in [
        (QPalette.Window,BG),(QPalette.WindowText,TEXT),(QPalette.Base,CARD),
        (QPalette.AlternateBase,SURFACE),(QPalette.Text,TEXT),(QPalette.Button,SURFACE),
        (QPalette.ButtonText,TEXT),(QPalette.Highlight,ACCENT),(QPalette.HighlightedText,"#0A0A0F"),
    ]: pal.setColor(role, QColor(color))
    app.setPalette(pal)

    try:
        w = MainWindow()
        w.show()
    except Exception as e:
        traceback.print_exc()
        err_box = QMessageBox()
        err_box.setIcon(QMessageBox.Critical)
        err_box.setWindowTitle("❌ خطأ في التشغيل")
        err_box.setText(f"تعذّر تشغيل التطبيق:\n\n{e}")
        err_box.exec_()
        sys.exit(1)

    sys.exit(app.exec_())

if __name__ == "__main__":
    main()