import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date
import billing_db as db

# ─── Palette ─────────────────────────────────────────────────────────────────
BG       = "#F0F4FF"
HDR      = "#3D5A99"
HDR_FG   = "#FFFFFF"
CARD     = "#FFFFFF"
ACCENT   = "#3D5A99"
GREEN    = "#27AE60"
RED      = "#E74C3C"
YELLOW   = "#F39C12"
GRAY     = "#95A5A6"
FONT     = ("TH Sarabun New", 13)
FONT_B   = ("TH Sarabun New", 13, "bold")
FONT_H   = ("TH Sarabun New", 16, "bold")
FONT_T   = ("TH Sarabun New", 20, "bold")

MONTHS_TH = ["", "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม",
             "มิถุนายน", "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม",
             "พฤศจิกายน", "ธันวาคม"]


def fmt(n):
    try:
        return f"{float(n):,.2f}"
    except Exception:
        return str(n)


# ─── Reusable widgets ─────────────────────────────────────────────────────────

def make_entry(parent, label, row, default="", width=20):
    tk.Label(parent, text=label, font=FONT, bg=CARD, anchor="w").grid(
        row=row, column=0, sticky="w", padx=10, pady=4)
    var = tk.StringVar(value=str(default))
    e = tk.Entry(parent, textvariable=var, font=FONT, width=width,
                 relief="solid", bd=1)
    e.grid(row=row, column=1, sticky="ew", padx=10, pady=4)
    return var


def scrolled_frame(parent):
    canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
    sb = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    frame = tk.Frame(canvas, bg=BG)
    frame.bind("<Configure>",
               lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=frame, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)
    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    canvas.bind_all("<MouseWheel>", _on_mousewheel)
    return frame


# ─── Room card ────────────────────────────────────────────────────────────────

def room_card(parent, room, on_bill, on_edit, on_checkout):
    color = GREEN if room["is_occupied"] else GRAY
    status_txt = f"ผู้เช่า: {room['tenant_name']}" if room["is_occupied"] else "ว่าง"

    card = tk.Frame(parent, bg=CARD, bd=1, relief="solid")
    card.pack(fill="x", padx=12, pady=4)

    left = tk.Frame(card, bg=color, width=6)
    left.pack(side="left", fill="y")

    body = tk.Frame(card, bg=CARD)
    body.pack(side="left", fill="both", expand=True, padx=10, pady=6)

    tk.Label(body, text=f"ห้อง {room['room_number']}  (ชั้น {room['floor']})",
             font=FONT_B, bg=CARD, fg=ACCENT).pack(anchor="w")
    tk.Label(body, text=f"{status_txt}   |   ค่าเช่า {fmt(room['rent_price'])} บาท",
             font=FONT, bg=CARD, fg="#333").pack(anchor="w")

    btn_frame = tk.Frame(card, bg=CARD)
    btn_frame.pack(side="right", padx=8, pady=6)

    tk.Button(btn_frame, text="ทำบิล", font=FONT, bg=ACCENT, fg="white",
              relief="flat", padx=8, command=lambda: on_bill(room)).pack(side="left", padx=2)
    tk.Button(btn_frame, text="แก้ไข", font=FONT, bg=YELLOW, fg="white",
              relief="flat", padx=8, command=lambda: on_edit(room)).pack(side="left", padx=2)
    if room["is_occupied"]:
        tk.Button(btn_frame, text="เช็คเอาท์", font=FONT, bg=RED, fg="white",
                  relief="flat", padx=8,
                  command=lambda: on_checkout(room)).pack(side="left", padx=2)


# ─── Bill row ─────────────────────────────────────────────────────────────────

def bill_row(parent, bill, on_pay, on_delete, row_idx):
    bg = "#F9FFF9" if bill["is_paid"] else "#FFFBF0"
    f = tk.Frame(parent, bg=bg, bd=1, relief="groove")
    f.pack(fill="x", padx=8, pady=2)

    status_color = GREEN if bill["is_paid"] else YELLOW
    status_txt   = "ชำระแล้ว" if bill["is_paid"] else "ค้างชำระ"

    tk.Label(f, text=f"ห้อง {bill.get('room_number','')}", font=FONT_B,
             bg=bg, fg=ACCENT, width=10, anchor="w").grid(row=0, column=0, padx=6, pady=4)
    tk.Label(f, text=bill.get("tenant_name") or "-", font=FONT,
             bg=bg, width=16, anchor="w").grid(row=0, column=1, padx=4)
    tk.Label(f, text=f"รวม {fmt(bill['total'])} ฿", font=FONT_B,
             bg=bg, fg="#222", width=16, anchor="w").grid(row=0, column=2, padx=4)
    tk.Label(f, text=status_txt, font=FONT_B, fg=status_color,
             bg=bg, width=10).grid(row=0, column=3, padx=4)

    btn_f = tk.Frame(f, bg=bg)
    btn_f.grid(row=0, column=4, padx=6, pady=4, sticky="e")

    if not bill["is_paid"]:
        tk.Button(btn_f, text="รับชำระ", font=FONT, bg=GREEN, fg="white",
                  relief="flat", padx=6,
                  command=lambda: on_pay(bill)).pack(side="left", padx=2)
    tk.Button(btn_f, text="ลบ", font=FONT, bg=RED, fg="white",
              relief="flat", padx=6,
              command=lambda: on_delete(bill)).pack(side="left", padx=2)


# ─── Main App ─────────────────────────────────────────────────────────────────

class DormBillingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ระบบทำบิลหอพัก")
        self.geometry("900x650")
        self.configure(bg=BG)
        self.resizable(True, True)
        self._build_header()
        self._build_nav()
        self.content = tk.Frame(self, bg=BG)
        self.content.pack(fill="both", expand=True)
        self.show_rooms()

    # ── Header ────────────────────────────────────────────────────────────────

    def _build_header(self):
        hdr = tk.Frame(self, bg=HDR, height=56)
        hdr.pack(fill="x")
        dorm = db.get_setting("dorm_name")
        tk.Label(hdr, text=f"  {dorm}", font=FONT_T, bg=HDR, fg=HDR_FG).pack(
            side="left", pady=8)
        tk.Label(hdr, text="ระบบทำบิลหอพัก", font=FONT, bg=HDR, fg="#BCC8E8").pack(
            side="left", pady=8, padx=6)

    # ── Nav ───────────────────────────────────────────────────────────────────

    def _build_nav(self):
        nav = tk.Frame(self, bg="#2C4173", height=36)
        nav.pack(fill="x")

        def nav_btn(text, cmd):
            b = tk.Button(nav, text=text, font=FONT_B, bg="#2C4173", fg="white",
                          relief="flat", padx=14, pady=4, cursor="hand2",
                          activebackground=ACCENT, activeforeground="white",
                          command=cmd)
            b.pack(side="left")

        nav_btn("ห้องพัก", self.show_rooms)
        nav_btn("บิลรายเดือน", self.show_monthly_bills)
        nav_btn("ตั้งค่า", self.show_settings)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _section_title(self, text):
        tk.Label(self.content, text=text, font=FONT_H, bg=BG,
                 fg=ACCENT).pack(anchor="w", padx=16, pady=(12, 4))

    # ──────────────────────────────────────────────────────────────────────────
    # PAGE: Rooms
    # ──────────────────────────────────────────────────────────────────────────

    def show_rooms(self):
        self._clear_content()
        self._section_title("จัดการห้องพัก")

        toolbar = tk.Frame(self.content, bg=BG)
        toolbar.pack(fill="x", padx=16, pady=(0, 6))
        tk.Button(toolbar, text="+ เพิ่มห้อง", font=FONT_B, bg=GREEN, fg="white",
                  relief="flat", padx=10, pady=4,
                  command=self.dlg_add_room).pack(side="left")

        rooms = db.get_all_rooms()
        if not rooms:
            tk.Label(self.content, text="ยังไม่มีห้องพัก กด '+ เพิ่มห้อง' เพื่อเริ่มต้น",
                     font=FONT, bg=BG, fg=GRAY).pack(pady=40)
            return

        scr = tk.Frame(self.content, bg=BG)
        scr.pack(fill="both", expand=True, padx=4)
        inner = scrolled_frame(scr)

        for r in rooms:
            room_card(inner, r, self.dlg_make_bill, self.dlg_edit_room, self._checkout)

    def _checkout(self, room):
        if messagebox.askyesno("เช็คเอาท์",
                               f"ยืนยันเช็คเอาท์ห้อง {room['room_number']}?"):
            db.checkout_room(room["id"])
            self.show_rooms()

    # ──────────────────────────────────────────────────────────────────────────
    # PAGE: Monthly Bills
    # ──────────────────────────────────────────────────────────────────────────

    def show_monthly_bills(self):
        self._clear_content()
        today = date.today()

        top = tk.Frame(self.content, bg=BG)
        top.pack(fill="x", padx=16, pady=(12, 4))
        self._section_title_inline(top, "บิลรายเดือน")

        # month / year picker
        picker = tk.Frame(self.content, bg=BG)
        picker.pack(fill="x", padx=16, pady=4)

        tk.Label(picker, text="เดือน:", font=FONT, bg=BG).pack(side="left")
        self._month_var = tk.IntVar(value=today.month)
        month_cb = ttk.Combobox(picker, textvariable=self._month_var,
                                values=list(range(1, 13)), width=4, font=FONT,
                                state="readonly")
        month_cb.pack(side="left", padx=4)

        tk.Label(picker, text="ปี:", font=FONT, bg=BG).pack(side="left", padx=(10, 0))
        self._year_var = tk.IntVar(value=today.year)
        year_cb = ttk.Combobox(picker, textvariable=self._year_var,
                               values=list(range(today.year - 5, today.year + 2)),
                               width=6, font=FONT, state="readonly")
        year_cb.pack(side="left", padx=4)

        tk.Button(picker, text="แสดง", font=FONT_B, bg=ACCENT, fg="white",
                  relief="flat", padx=10,
                  command=self._refresh_monthly).pack(side="left", padx=8)

        # summary bar
        self._summary_bar = tk.Frame(self.content, bg="#E8EEF9", bd=1, relief="groove")
        self._summary_bar.pack(fill="x", padx=16, pady=4)

        # bill list area
        self._bill_area = tk.Frame(self.content, bg=BG)
        self._bill_area.pack(fill="both", expand=True, padx=4)

        self._refresh_monthly()

    def _section_title_inline(self, parent, text):
        tk.Label(parent, text=text, font=FONT_H, bg=BG, fg=ACCENT).pack(
            side="left", padx=(0, 20))

    def _refresh_monthly(self):
        year  = self._year_var.get()
        month = self._month_var.get()

        # summary
        for w in self._summary_bar.winfo_children():
            w.destroy()
        s = db.monthly_summary(year, month)
        infos = [
            (f"บิลทั้งหมด: {s.get('total_bills', 0)} ใบ", ACCENT),
            (f"ยอดรวม: {fmt(s.get('total_amount') or 0)} ฿", "#222"),
            (f"ชำระแล้ว: {fmt(s.get('paid_amount') or 0)} ฿  ({s.get('paid_count',0)} ใบ)", GREEN),
            (f"ค้างชำระ: {fmt(s.get('unpaid_amount') or 0)} ฿  ({s.get('unpaid_count',0)} ใบ)", RED),
        ]
        for text, color in infos:
            tk.Label(self._summary_bar, text=text, font=FONT, bg="#E8EEF9",
                     fg=color).pack(side="left", padx=14, pady=6)

        # bill rows
        for w in self._bill_area.winfo_children():
            w.destroy()
        bills = db.get_bills_by_month(year, month)
        if not bills:
            tk.Label(self._bill_area,
                     text=f"ไม่มีบิลเดือน {MONTHS_TH[month]} {year}",
                     font=FONT, bg=BG, fg=GRAY).pack(pady=30)
            return
        inner = scrolled_frame(self._bill_area)
        for i, bill in enumerate(bills):
            bill_row(inner, bill,
                     on_pay=self._pay_bill,
                     on_delete=self._delete_bill,
                     row_idx=i)

    def _pay_bill(self, bill):
        if messagebox.askyesno("รับชำระ",
                               f"ยืนยันรับชำระบิลห้อง {bill['room_number']} ยอด {fmt(bill['total'])} บาท?"):
            db.mark_paid(bill["id"])
            self._refresh_monthly()

    def _delete_bill(self, bill):
        if messagebox.askyesno("ลบบิล",
                               f"ยืนยันลบบิลห้อง {bill['room_number']} เดือน {MONTHS_TH[bill['month']]}?"):
            db.delete_bill(bill["id"])
            self._refresh_monthly()

    # ──────────────────────────────────────────────────────────────────────────
    # PAGE: Settings
    # ──────────────────────────────────────────────────────────────────────────

    def show_settings(self):
        self._clear_content()
        self._section_title("ตั้งค่าระบบ")

        card = tk.Frame(self.content, bg=CARD, bd=1, relief="solid")
        card.pack(padx=40, pady=10, fill="x")
        card.columnconfigure(1, weight=1)

        self._s_dorm   = make_entry(card, "ชื่อหอพัก", 0,
                                    db.get_setting("dorm_name"), width=30)
        self._s_rent   = make_entry(card, "ค่าเช่าเริ่มต้น (บาท/เดือน)", 1,
                                    db.get_setting("default_rent"))
        self._s_elec   = make_entry(card, "ค่าไฟ (บาท/หน่วย)", 2,
                                    db.get_setting("elec_rate"))
        self._s_water  = make_entry(card, "ค่าน้ำ (บาท/หน่วย)", 3,
                                    db.get_setting("water_rate"))

        tk.Button(card, text="บันทึก", font=FONT_B, bg=GREEN, fg="white",
                  relief="flat", padx=16, pady=4,
                  command=self._save_settings).grid(
            row=4, column=0, columnspan=2, pady=12)

    def _save_settings(self):
        db.set_setting("dorm_name",    self._s_dorm.get().strip())
        db.set_setting("default_rent", self._s_rent.get().strip())
        db.set_setting("elec_rate",    self._s_elec.get().strip())
        db.set_setting("water_rate",   self._s_water.get().strip())
        messagebox.showinfo("สำเร็จ", "บันทึกการตั้งค่าเรียบร้อย")

    # ──────────────────────────────────────────────────────────────────────────
    # DIALOG: Add Room
    # ──────────────────────────────────────────────────────────────────────────

    def dlg_add_room(self):
        dlg = tk.Toplevel(self)
        dlg.title("เพิ่มห้องพัก")
        dlg.configure(bg=CARD)
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.columnconfigure(1, weight=1)

        v_num   = make_entry(dlg, "หมายเลขห้อง", 0, "101")
        v_floor = make_entry(dlg, "ชั้น", 1, "1")
        v_rent  = make_entry(dlg, "ค่าเช่า (บาท/เดือน)", 2,
                             db.get_setting("default_rent"))

        def save():
            try:
                num   = v_num.get().strip()
                floor = int(v_floor.get())
                rent  = float(v_rent.get())
                if not num:
                    messagebox.showerror("ผิดพลาด", "กรุณากรอกหมายเลขห้อง", parent=dlg)
                    return
                db.add_room(num, floor, rent)
                dlg.destroy()
                self.show_rooms()
            except ValueError:
                messagebox.showerror("ผิดพลาด", "ตัวเลขไม่ถูกต้อง", parent=dlg)

        tk.Button(dlg, text="บันทึก", font=FONT_B, bg=GREEN, fg="white",
                  relief="flat", padx=16, pady=4, command=save).grid(
            row=3, column=0, columnspan=2, pady=12)

    # ──────────────────────────────────────────────────────────────────────────
    # DIALOG: Edit Room / Check-in
    # ──────────────────────────────────────────────────────────────────────────

    def dlg_edit_room(self, room):
        dlg = tk.Toplevel(self)
        dlg.title(f"แก้ไขห้อง {room['room_number']}")
        dlg.configure(bg=CARD)
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.columnconfigure(1, weight=1)

        v_num    = make_entry(dlg, "หมายเลขห้อง", 0, room["room_number"])
        v_floor  = make_entry(dlg, "ชั้น", 1, room["floor"])
        v_rent   = make_entry(dlg, "ค่าเช่า (บาท/เดือน)", 2, room["rent_price"])

        tk.Label(dlg, text="─── ข้อมูลผู้เช่า ───", font=FONT_B,
                 bg=CARD, fg=ACCENT).grid(row=3, column=0, columnspan=2, pady=(10, 2))

        v_occ    = tk.IntVar(value=room["is_occupied"])
        tk.Checkbutton(dlg, text="มีผู้เช่า", variable=v_occ,
                       font=FONT, bg=CARD).grid(row=4, column=0, columnspan=2, sticky="w", padx=10)
        v_name   = make_entry(dlg, "ชื่อผู้เช่า", 5, room["tenant_name"] or "")
        v_phone  = make_entry(dlg, "เบอร์โทร", 6, room["tenant_phone"] or "")
        v_movein = make_entry(dlg, "วันที่เข้าพัก (YYYY-MM-DD)", 7,
                              room["move_in_date"] or date.today().isoformat())

        def save():
            try:
                db.update_room(
                    room["id"],
                    v_num.get().strip(),
                    int(v_floor.get()),
                    float(v_rent.get()),
                    v_occ.get(),
                    v_name.get().strip() or None,
                    v_phone.get().strip() or None,
                    v_movein.get().strip() or None,
                )
                dlg.destroy()
                self.show_rooms()
            except ValueError:
                messagebox.showerror("ผิดพลาด", "ตัวเลขไม่ถูกต้อง", parent=dlg)

        tk.Button(dlg, text="บันทึก", font=FONT_B, bg=GREEN, fg="white",
                  relief="flat", padx=16, pady=4, command=save).grid(
            row=8, column=0, columnspan=2, pady=12)

        def delete_room():
            if messagebox.askyesno("ลบห้อง", f"ยืนยันลบห้อง {room['room_number']} และบิลทั้งหมด?",
                                   parent=dlg):
                db.delete_room(room["id"])
                dlg.destroy()
                self.show_rooms()

        tk.Button(dlg, text="ลบห้องนี้", font=FONT, bg=RED, fg="white",
                  relief="flat", padx=10,
                  command=delete_room).grid(row=9, column=0, columnspan=2, pady=(0, 10))

    # ──────────────────────────────────────────────────────────────────────────
    # DIALOG: Make Bill
    # ──────────────────────────────────────────────────────────────────────────

    def dlg_make_bill(self, room):
        dlg = tk.Toplevel(self)
        dlg.title(f"ทำบิลห้อง {room['room_number']}")
        dlg.configure(bg=CARD)
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.columnconfigure(1, weight=1)

        today = date.today()
        e_prev, w_prev = db.get_last_meter(room["id"], today.year, today.month)

        tk.Label(dlg, text="─── ช่วงเวลา ───", font=FONT_B,
                 bg=CARD, fg=ACCENT).grid(row=0, column=0, columnspan=2, pady=(10, 2))
        v_year  = make_entry(dlg, "ปี", 1, today.year)
        v_month = make_entry(dlg, "เดือน (1-12)", 2, today.month)
        v_due   = make_entry(dlg, "วันครบกำหนด (YYYY-MM-DD)", 3,
                             f"{today.year}-{today.month:02d}-25")

        tk.Label(dlg, text="─── ค่าเช่าและค่าบริการ ───", font=FONT_B,
                 bg=CARD, fg=ACCENT).grid(row=4, column=0, columnspan=2, pady=(10, 2))
        v_rent  = make_entry(dlg, "ค่าเช่า (บาท)", 5, room["rent_price"])

        tk.Label(dlg, text="─── มิเตอร์ไฟฟ้า ───", font=FONT_B,
                 bg=CARD, fg=ACCENT).grid(row=6, column=0, columnspan=2, pady=(10, 2))
        v_eprev = make_entry(dlg, "เลขมิเตอร์ก่อนหน้า", 7, e_prev)
        v_ecurr = make_entry(dlg, "เลขมิเตอร์ปัจจุบัน", 8, e_prev)
        v_erate = make_entry(dlg, "ค่าไฟ (บาท/หน่วย)", 9, db.get_setting("elec_rate"))

        tk.Label(dlg, text="─── มิเตอร์น้ำ ───", font=FONT_B,
                 bg=CARD, fg=ACCENT).grid(row=10, column=0, columnspan=2, pady=(10, 2))
        v_wprev = make_entry(dlg, "เลขมิเตอร์ก่อนหน้า", 11, w_prev)
        v_wcurr = make_entry(dlg, "เลขมิเตอร์ปัจจุบัน", 12, w_prev)
        v_wrate = make_entry(dlg, "ค่าน้ำ (บาท/หน่วย)", 13, db.get_setting("water_rate"))

        tk.Label(dlg, text="─── ค่าใช้จ่ายอื่นๆ ───", font=FONT_B,
                 bg=CARD, fg=ACCENT).grid(row=14, column=0, columnspan=2, pady=(10, 2))
        v_other      = make_entry(dlg, "ค่าใช้จ่ายอื่น (บาท)", 15, "0")
        v_other_note = make_entry(dlg, "หมายเหตุ", 16, "")

        total_lbl = tk.Label(dlg, text="ยอดรวม: -", font=FONT_H, bg=CARD, fg=ACCENT)
        total_lbl.grid(row=17, column=0, columnspan=2, pady=6)

        def recalc(*_):
            try:
                rent  = float(v_rent.get() or 0)
                eu    = max(float(v_ecurr.get() or 0) - float(v_eprev.get() or 0), 0)
                er    = float(v_erate.get() or 0)
                wu    = max(float(v_wcurr.get() or 0) - float(v_wprev.get() or 0), 0)
                wr    = float(v_wrate.get() or 0)
                oth   = float(v_other.get() or 0)
                total = rent + eu * er + wu * wr + oth
                total_lbl.config(
                    text=f"ยอดรวม: {fmt(total)} บาท  "
                         f"(ไฟ {eu:.1f} หน่วย = {fmt(eu*er)} ฿, "
                         f"น้ำ {wu:.1f} หน่วย = {fmt(wu*wr)} ฿)")
            except ValueError:
                total_lbl.config(text="ยอดรวม: ตัวเลขไม่ถูกต้อง")

        for v in (v_rent, v_eprev, v_ecurr, v_erate, v_wprev, v_wcurr, v_wrate, v_other):
            v.trace_add("write", recalc)
        recalc()

        def save():
            try:
                db.save_bill(
                    room_id      = room["id"],
                    year         = int(v_year.get()),
                    month        = int(v_month.get()),
                    rent         = float(v_rent.get()),
                    elec_prev    = float(v_eprev.get()),
                    elec_curr    = float(v_ecurr.get()),
                    elec_rate    = float(v_erate.get()),
                    water_prev   = float(v_wprev.get()),
                    water_curr   = float(v_wcurr.get()),
                    water_rate   = float(v_wrate.get()),
                    other_charges= float(v_other.get()),
                    other_note   = v_other_note.get().strip() or None,
                    due_date     = v_due.get().strip() or None,
                )
                dlg.destroy()
                messagebox.showinfo("สำเร็จ", "บันทึกบิลเรียบร้อยแล้ว")
            except Exception as ex:
                messagebox.showerror("ผิดพลาด", str(ex), parent=dlg)

        tk.Button(dlg, text="บันทึกบิล", font=FONT_B, bg=GREEN, fg="white",
                  relief="flat", padx=16, pady=6, command=save).grid(
            row=18, column=0, columnspan=2, pady=12)


if __name__ == "__main__":
    app = DormBillingApp()
    app.mainloop()
