"""
PDF Report Generator for The Fringe Business System
Generates standards-compliant, publication-quality A4 PDF documents
with corporate styling, multi-page pagination, KPI metric cards, and data tables.
Zero external dependencies (pure Python).
"""

from datetime import datetime


class ReportPDFBuilder:
    def __init__(self, title, subtitle="", date_range_label="All Time", business_unit="Bar & Lounge"):
        self.title = title
        self.subtitle = subtitle
        self.date_range_label = date_range_label
        self.business_unit = business_unit
        
        self.width = 595.28   # A4 width in pt
        self.height = 841.89  # A4 height in pt
        self.margin_left = 40.0
        self.margin_right = 555.0
        self.content_width = self.margin_right - self.margin_left # 515 pt
        self.margin_bottom = 50.0
        
        self.pages = []
        self.current_page_stream = []
        self.cursor_y = self.height - 40.0
        self.page_number = 1

        # Start first page
        self._new_page(is_first=True)

    def _new_page(self, is_first=False):
        if not is_first:
            self._draw_footer()
            self.pages.append("".join(self.current_page_stream))
            self.current_page_stream = []
            self.page_number += 1

        self.cursor_y = self.height - 40.0
        if is_first:
            self._draw_document_header()
        else:
            self._draw_subsequent_page_header()

    def _draw_footer(self):
        # Footer divider line
        self.draw_line(self.margin_left, self.margin_bottom, self.margin_right, self.margin_bottom, (0.8, 0.85, 0.9), 0.75)
        # Footer text
        gen_time = datetime.now().strftime("%Y-%m-%d %H:%M")
        footer_text = f"The Fringe Enterprises (Tanzania)  |  Generated: {gen_time}  |  Currency: TSH"
        self.draw_text(footer_text, self.margin_left, self.margin_bottom - 14, size=8, color=(0.45, 0.5, 0.6))
        page_str = f"Page {self.page_number}"
        self.draw_text(page_str, self.margin_right - 45, self.margin_bottom - 14, size=8, bold=True, color=(0.45, 0.5, 0.6))

    def _draw_document_header(self):
        # Top banner background
        self.draw_rect(self.margin_left, self.cursor_y - 48, self.content_width, 52, fill_color=(0.06, 0.12, 0.22), stroke_color=(0.15, 0.25, 0.4))
        
        # Company & System tag
        self.draw_text("THE FRINGE BUSINESS SYSTEM  •  TANZANIA (TSH)", self.margin_left + 14, self.cursor_y - 14, size=8, bold=True, color=(0.95, 0.75, 0.2))
        # Main Title
        self.draw_text(self.title.upper(), self.margin_left + 14, self.cursor_y - 30, size=14, bold=True, color=(1.0, 1.0, 1.0))
        # Subtitle
        sub = f"Unit: {self.business_unit}  |  Period: {self.date_range_label}"
        self.draw_text(sub, self.margin_left + 14, self.cursor_y - 43, size=8.5, color=(0.75, 0.82, 0.9))

        self.cursor_y -= 62

    def _draw_subsequent_page_header(self):
        self.draw_line(self.margin_left, self.cursor_y, self.margin_right, self.cursor_y, (0.75, 0.8, 0.88), 0.75)
        header_text = f"{self.title}  •  {self.business_unit}  ({self.date_range_label})"
        self.draw_text(header_text, self.margin_left, self.cursor_y + 4, size=8, bold=True, color=(0.3, 0.4, 0.5))
        self.cursor_y -= 18

    def ensure_space(self, required_pt):
        if self.cursor_y - required_pt < self.margin_bottom + 10:
            self._new_page()

    def draw_text(self, text, x, y, size=10, bold=False, italic=False, color=(0.1, 0.1, 0.1)):
        font = "/F2" if bold else ("/F3" if italic else "/F1")
        r, g, b = color
        clean = str(text).replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        self.current_page_stream.append(
            f"BT {r:.2f} {g:.2f} {b:.2f} rg {font} {size} Tf {x:.2f} {y:.2f} Td ({clean}) Tj ET\n"
        )

    def draw_rect(self, x, y, w, h, fill_color=(0.95, 0.95, 0.95), stroke_color=None, stroke_width=0.75):
        r, g, b = fill_color
        cmd = f"{r:.2f} {g:.2f} {b:.2f} rg {x:.2f} {y:.2f} {w:.2f} {h:.2f} re f\n"
        if stroke_color:
            sr, sg, sb = stroke_color
            cmd += f"{sr:.2f} {sg:.2f} {sb:.2f} RG {stroke_width:.2f} w {x:.2f} {y:.2f} {w:.2f} {h:.2f} re s\n"
        self.current_page_stream.append(cmd)

    def draw_line(self, x1, y1, x2, y2, stroke_color=(0.8, 0.8, 0.8), width=1.0):
        r, g, b = stroke_color
        self.current_page_stream.append(
            f"{r:.2f} {g:.2f} {b:.2f} RG {width:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S\n"
        )

    def add_section_header(self, title):
        self.ensure_space(32)
        self.cursor_y -= 6
        self.draw_rect(self.margin_left, self.cursor_y - 16, self.content_width, 18, fill_color=(0.93, 0.95, 0.98), stroke_color=(0.75, 0.82, 0.92))
        self.draw_text(title.upper(), self.margin_left + 8, self.cursor_y - 12, size=9.5, bold=True, color=(0.1, 0.25, 0.5))
        self.cursor_y -= 24

    def add_kpi_grid(self, kpis):
        """
        kpis: list of dicts [{'label': 'Total Revenue', 'value': 'TSH 1,200.00', 'sub': '24 orders', 'color': (0.1, 0.4, 0.8)}]
        """
        count = len(kpis)
        if count == 0:
            return
        
        card_height = 42
        self.ensure_space(card_height + 10)
        gap = 8
        card_w = (self.content_width - (gap * (count - 1))) / count

        for i, kpi in enumerate(kpis):
            card_x = self.margin_left + i * (card_w + gap)
            card_y = self.cursor_y - card_height

            # Card background
            self.draw_rect(card_x, card_y, card_w, card_height, fill_color=(0.96, 0.97, 0.99), stroke_color=(0.82, 0.86, 0.92))
            
            # Label
            self.draw_text(kpi.get('label', '').upper(), card_x + 8, card_y + 30, size=7.5, bold=True, color=(0.4, 0.45, 0.55))
            # Value
            val_col = kpi.get('color', (0.05, 0.15, 0.35))
            self.draw_text(kpi.get('value', ''), card_x + 8, card_y + 16, size=11, bold=True, color=val_col)
            # Subtitle
            sub = kpi.get('sub', '')
            if sub:
                self.draw_text(sub, card_x + 8, card_y + 6, size=7, color=(0.5, 0.55, 0.6))

        self.cursor_y -= (card_height + 12)

    def add_table(self, headers, rows, col_widths, alignments=None):
        """
        headers: list of strings ['Product', 'Units', 'Revenue (TSH)']
        rows: list of lists
        col_widths: list of float widths (summing approx to 515)
        alignments: list of 'L' or 'R'
        """
        if not rows:
            self.ensure_space(24)
            self.draw_text("No records found for this reporting criteria.", self.margin_left + 10, self.cursor_y - 12, size=9, italic=True, color=(0.5, 0.5, 0.5))
            self.cursor_y -= 22
            return

        if not alignments:
            alignments = ['L'] * len(headers)

        header_height = 18
        row_height = 15

        def render_header():
            self.draw_rect(self.margin_left, self.cursor_y - header_height, self.content_width, header_height, fill_color=(0.15, 0.22, 0.32))
            cx = self.margin_left
            for idx, h in enumerate(headers):
                w = col_widths[idx]
                align = alignments[idx]
                tx = cx + 6 if align == 'L' else cx + w - 6 - (len(h) * 4.2)
                self.draw_text(h, max(cx + 4, tx), self.cursor_y - 12, size=8, bold=True, color=(1, 1, 1))
                cx += w
            self.cursor_y -= header_height

        self.ensure_space(header_height + row_height * 2)
        render_header()

        for r_idx, row in enumerate(rows):
            if self.cursor_y - row_height < self.margin_bottom + 10:
                self._new_page()
                render_header()

            bg_col = (0.97, 0.98, 1.0) if r_idx % 2 == 1 else (1.0, 1.0, 1.0)
            self.draw_rect(self.margin_left, self.cursor_y - row_height, self.content_width, row_height, fill_color=bg_col)
            self.draw_line(self.margin_left, self.cursor_y - row_height, self.margin_right, self.cursor_y - row_height, (0.9, 0.92, 0.95), 0.5)

            cx = self.margin_left
            for c_idx, cell in enumerate(row):
                w = col_widths[c_idx]
                align = alignments[c_idx]
                txt = str(cell)
                # Truncate if too long
                max_chars = max(4, int(w / 5.2))
                if len(txt) > max_chars:
                    txt = txt[:max_chars - 2] + ".."

                tx = cx + 6 if align == 'L' else cx + w - 6 - (len(txt) * 4.5)
                self.draw_text(txt, max(cx + 4, tx), self.cursor_y - 11, size=7.8, color=(0.15, 0.18, 0.25))
                cx += w

            self.cursor_y -= row_height

        self.cursor_y -= 8

    def build(self):
        # Finalize last page
        self._draw_footer()
        self.pages.append("".join(self.current_page_stream))

        page_count = len(self.pages)
        page_obj_ids = [3 + i for i in range(page_count)]
        content_obj_ids = [3 + page_count + i for i in range(page_count)]
        font1_id = 3 + 2 * page_count
        font2_id = font1_id + 1
        font3_id = font1_id + 2

        objects = []
        # Catalog
        objects.append(f"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
        # Pages
        kids_str = " ".join(f"{pid} 0 R" for pid in page_obj_ids)
        objects.append(f"2 0 obj\n<< /Type /Pages /Kids [{kids_str}] /Count {page_count} >>\nendobj\n")

        # Page objects
        res_dict = f"<< /Font << /F1 {font1_id} 0 R /F2 {font2_id} 0 R /F3 {font3_id} 0 R >> >>"
        for i in range(page_count):
            pid = page_obj_ids[i]
            cid = content_obj_ids[i]
            objects.append(
                f"{pid} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.width:.2f} {self.height:.2f}] "
                f"/Contents {cid} 0 R /Resources {res_dict} >>\nendobj\n"
            )

        # Content streams
        for i in range(page_count):
            cid = content_obj_ids[i]
            stream_data = self.pages[i].encode('latin-1', 'replace')
            objects.append(
                f"{cid} 0 obj\n<< /Length {len(stream_data)} >>\nstream\n{stream_data.decode('latin-1')}endstream\nendobj\n"
            )

        # Fonts (Standard 14 PDF fonts guaranteed in all PDF engines)
        objects.append(f"{font1_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")
        objects.append(f"{font2_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n")
        objects.append(f"{font3_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique >>\nendobj\n")

        # Construct file layout
        out = []
        out.append("%PDF-1.4\n")
        offsets = [0]
        curr_offset = len(out[0].encode('latin-1'))

        for obj in objects:
            offsets.append(curr_offset)
            encoded = obj.encode('latin-1')
            curr_offset += len(encoded)
            out.append(obj)

        startxref = curr_offset
        total_objs = len(objects) + 1
        out.append(f"xref\n0 {total_objs}\n")
        out.append("0000000000 65535 f \n")
        for off in offsets[1:]:
            out.append(f"{off:010d} 00000 n \n")

        out.append(f"trailer\n<< /Size {total_objs} /Root 1 0 R >>\nstartxref\n{startxref}\n%%EOF\n")
        return "".join(out).encode('latin-1')


def _approx_text_width(text, size, bold=False):
    """Estimate Helvetica text width in points for clean right/center alignment."""
    factor = 0.56 if bold else 0.52
    return len(str(text)) * size * factor


def _wrap_text(text, max_chars):
    words = str(text or '').split()
    if not words:
        return []
    lines = []
    cur = words[0]
    for w in words[1:]:
        if len(cur) + 1 + len(w) <= max_chars:
            cur += ' ' + w
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def build_proforma_quotation_pdf(quote):
    """
    Generate an official A4 Proforma Invoice / Quotation PDF that matches
    the exact on-screen printable Proforma Invoice sheet layout.
    """
    from decimal import Decimal
    from datetime import timedelta

    pdf = ReportPDFBuilder.__new__(ReportPDFBuilder)
    pdf.width = 595.28
    pdf.height = 841.89
    pdf.margin_left = 42.0
    pdf.margin_right = 553.28
    pdf.content_width = pdf.margin_right - pdf.margin_left  # 511.28 pt
    pdf.margin_bottom = 45.0
    pdf.pages = []
    pdf.current_page_stream = []
    pdf.cursor_y = pdf.height - 46.0
    pdf.page_number = 1

    # Color palette matching the exact on-screen Proforma sheet
    NAVY = (0.06, 0.09, 0.16)       # #0f172a
    SLATE_DARK = (0.12, 0.16, 0.23) # #1e293b
    SLATE_MED = (0.28, 0.33, 0.41)  # #475569
    SLATE_MUTED = (0.39, 0.45, 0.55)# #64748b
    BORDER = (0.89, 0.91, 0.94)     # #e2e8f0
    SURFACE = (0.97, 0.98, 0.99)    # #f8fafc
    WHITE = (1.0, 1.0, 1.0)

    def draw_right(text, right_x, y, size=9, bold=False, color=NAVY):
        tw = _approx_text_width(text, size, bold=bold)
        pdf.draw_text(text, right_x - tw, y, size=size, bold=bold, color=color)

    def draw_center(text, center_x, y, size=9, bold=False, color=NAVY):
        tw = _approx_text_width(text, size, bold=bold)
        pdf.draw_text(text, center_x - (tw / 2.0), y, size=size, bold=bold, color=color)

    def draw_dashed_line(x1, y1, x2, y2, color=(0.58, 0.64, 0.72), width=0.8):
        r, g, b = color
        pdf.current_page_stream.append(
            f"q [3 3] 0 d {r:.2f} {g:.2f} {b:.2f} RG {width:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S Q\n"
        )

    # Parse dates & amounts
    q_ref = str(quote.get('quote_number') or quote.get('id') or 'QUO-DRAFT')
    created_raw = str(quote.get('created_at') or '')
    try:
        created_dt = datetime.fromisoformat(created_raw.replace('Z', '+00:00'))
    except Exception:
        created_dt = datetime.now()
    date_issued = created_dt.strftime('%d/%m/%Y')

    valid_raw = quote.get('valid_until')
    if valid_raw:
        try:
            valid_dt = datetime.fromisoformat(str(valid_raw).replace('Z', '+00:00'))
            valid_until = valid_dt.strftime('%d/%m/%Y')
        except Exception:
            valid_until = str(valid_raw)
    else:
        valid_until = (created_dt + timedelta(days=30)).strftime('%d/%m/%Y')

    cust_name = str(quote.get('customer_name') or 'Walk-in Wholesale Client')
    cust_phone = str(quote.get('customer_phone') or quote.get('customer_contact') or '').strip()
    cust_email = str(quote.get('customer_email') or '').strip()

    total_amt = Decimal(str(quote.get('total_amount') or quote.get('final_amount') or '0.00'))
    vat_included = (total_amt * Decimal('0.18') / Decimal('1.18')).quantize(Decimal('0.01'))

    # ==========================================================
    # 1. HEADER: COMPANY BRAND (LEFT) + PROFORMA STAMP (RIGHT)
    # ==========================================================
    y = pdf.cursor_y
    pdf.draw_text("FRINGE INVESTMENT COMPANY LIMITED", pdf.margin_left, y, size=13.5, bold=True, color=NAVY)
    pdf.draw_text("Stationery, Office Supplies, Printing & Wholesale Distribution", pdf.margin_left, y - 16, size=8.5, bold=True, color=SLATE_MED)
    pdf.draw_text("P.O. Box 1024, Commercial District, Tanzania | Phone: +255 700 000 000", pdf.margin_left, y - 29, size=8, color=SLATE_MUTED)
    pdf.draw_text("TIN: 142-985-321 | VRN: 40-023819-W", pdf.margin_left, y - 41, size=8, color=SLATE_MUTED)

    # Right Proforma Stamp Pill
    stamp_w = 186.0
    stamp_h = 22.0
    stamp_x = pdf.margin_right - stamp_w
    pdf.draw_rect(stamp_x, y - 8, stamp_w, stamp_h, fill_color=NAVY)
    draw_center("PROFORMA INVOICE / QUOTATION", stamp_x + (stamp_w / 2.0), y, size=8.5, bold=True, color=WHITE)

    # Right Reference Rows
    ref_y = y - 22
    for lbl, val in [("Quote Ref:", q_ref), ("Date Issued:", date_issued), ("Valid Until:", valid_until)]:
        val_w = _approx_text_width(val, 8.5, bold=True)
        draw_right(val, pdf.margin_right, ref_y, size=8.5, bold=True, color=NAVY)
        draw_right(lbl, pdf.margin_right - val_w - 6, ref_y, size=8.5, bold=False, color=SLATE_MUTED)
        ref_y -= 13

    # Solid Navy Header Rule
    y -= 58
    pdf.draw_line(pdf.margin_left, y, pdf.margin_right, y, stroke_color=NAVY, width=1.6)
    y -= 18

    # ==========================================================
    # 2. CLIENT & BANK PAYMENT DETAILS BOX
    # ==========================================================
    box_h = 84.0
    pdf.draw_rect(pdf.margin_left, y - box_h, pdf.content_width, box_h, fill_color=SURFACE, stroke_color=BORDER, stroke_width=0.8)

    left_col_x = pdf.margin_left + 16
    right_col_x = pdf.margin_left + (pdf.content_width * 0.50) + 6

    pdf.draw_text("QUOTATION PREPARED FOR:", left_col_x, y - 18, size=7.5, bold=True, color=SLATE_MUTED)
    pdf.draw_text(cust_name, left_col_x, y - 35, size=11.5, bold=True, color=NAVY)
    meta_y = y - 49
    if cust_phone:
        pdf.draw_text(f"Phone: {cust_phone}", left_col_x, meta_y, size=8.2, color=SLATE_MED)
        meta_y -= 12
    if cust_email:
        pdf.draw_text(f"Email: {cust_email}", left_col_x, meta_y, size=8.2, color=SLATE_MED)

    pdf.draw_text("BANK PAYMENT DETAILS:", right_col_x, y - 18, size=7.5, bold=True, color=SLATE_MUTED)
    bank_lines = [
        ("Bank:", "CRDB Bank Plc"),
        ("Account Name:", "Fringe Investment Co. Ltd"),
        ("Account No:", "0150293847200"),
        ("Mobile Money Paybill:", "Lipa Namba 5829103"),
    ]
    by = y - 32
    for bl, bv in bank_lines:
        pdf.draw_text(bl, right_col_x, by, size=8.2, bold=True, color=SLATE_DARK)
        pdf.draw_text(bv, right_col_x + _approx_text_width(bl, 8.2, bold=True) + 4, by, size=8.2, color=SLATE_MED)
        by -= 12.5

    y -= (box_h + 20)

    # ==========================================================
    # 3. LINE ITEMS TABLE (DARK NAVY HEADER + CRISP WHITE ROWS)
    # ==========================================================
    col_widths = [28.0, 195.28, 70.0, 44.0, 87.0, 87.0]
    headers = ['#', 'Item Description', 'Packaging', 'Qty', 'Unit Price (TSH)', 'Subtotal (TSH)']
    aligns = ['C', 'L', 'L', 'C', 'R', 'R']

    hdr_h = 24.0
    pdf.draw_rect(pdf.margin_left, y - hdr_h, pdf.content_width, hdr_h, fill_color=NAVY)
    cx = pdf.margin_left
    for h_txt, w, al in zip(headers, col_widths, aligns):
        if al == 'L':
            pdf.draw_text(h_txt, cx + 8, y - 15.5, size=8.2, bold=True, color=WHITE)
        elif al == 'C':
            draw_center(h_txt, cx + (w / 2.0), y - 15.5, size=8.2, bold=True, color=WHITE)
        else:
            draw_right(h_txt, cx + w - 8, y - 15.5, size=8.2, bold=True, color=WHITE)
        cx += w
    y -= hdr_h

    row_h = 24.0
    items_list = quote.get('items') or []
    for idx, it in enumerate(items_list, start=1):
        qty = Decimal(str(it.get('quantity', 0)))
        u_price = Decimal(str(it.get('unit_price', 0)))
        sub = Decimal(str(it.get('subtotal', qty * u_price)))
        pkg = str(it.get('pack_name', 'Pack') if it.get('is_pack') else it.get('unit_name', 'Piece'))
        qty_str = str(int(qty) if qty == int(qty) else qty)
        vals = [
            str(idx),
            str(it.get('product_name', ''))[:42],
            pkg[:14],
            qty_str,
            f"{u_price:,.2f}",
            f"{sub:,.2f}"
        ]
        cx = pdf.margin_left
        for ci, (val, w, al) in enumerate(zip(vals, col_widths, aligns)):
            is_bold = ci in (1, 5)
            txt_color = NAVY if is_bold else SLATE_DARK
            if al == 'L':
                pdf.draw_text(val, cx + 8, y - 15.5, size=8.5, bold=is_bold, color=txt_color)
            elif al == 'C':
                draw_center(val, cx + (w / 2.0), y - 15.5, size=8.5, bold=is_bold, color=txt_color)
            else:
                draw_right(val, cx + w - 8, y - 15.5, size=8.5, bold=is_bold, color=txt_color)
            cx += w
        pdf.draw_line(pdf.margin_left, y - row_h, pdf.margin_right, y - row_h, stroke_color=BORDER, width=0.7)
        y -= row_h

    y -= 24

    # ==========================================================
    # 4. BOTTOM TWO-COLUMN: TERMS (LEFT) + TOTALS BOX (RIGHT)
    # ==========================================================
    terms_x = pdf.margin_left
    pdf.draw_text("Terms & Commercial Conditions", terms_x, y, size=8.8, bold=True, color=NAVY)
    notes_txt = str(quote.get('notes') or '1. Prices include all statutory taxes unless specified.')
    term_lines = _wrap_text(notes_txt, 54)
    term_lines.append("2. Payment strictly upon delivery or as agreed in formal credit terms.")
    term_lines.append("3. Goods delivered remain the property of Fringe Investment Co. until fully paid.")

    ty = y - 14
    for tl in term_lines[:6]:
        pdf.draw_text(tl, terms_x, ty, size=7.8, color=SLATE_MED)
        ty -= 11.5

    # Right Totals Card
    tot_w = 215.0
    tot_h = 74.0
    tot_x = pdf.margin_right - tot_w
    tot_top = y + 8
    pdf.draw_rect(tot_x, tot_top - tot_h, tot_w, tot_h, fill_color=SURFACE, stroke_color=BORDER, stroke_width=0.8)

    pdf.draw_text("Subtotal:", tot_x + 12, tot_top - 18, size=8.5, color=SLATE_MED)
    draw_right(f"TSH {total_amt:,.2f}", tot_x + tot_w - 12, tot_top - 18, size=8.5, color=SLATE_DARK)

    pdf.draw_text("VAT (18% Included):", tot_x + 12, tot_top - 33, size=8.5, color=SLATE_MED)
    draw_right(f"TSH {vat_included:,.2f}", tot_x + tot_w - 12, tot_top - 33, size=8.5, color=SLATE_DARK)

    pdf.draw_line(tot_x + 12, tot_top - 43, tot_x + tot_w - 12, tot_top - 43, stroke_color=NAVY, width=1.4)

    pdf.draw_text("TOTAL QUOTED:", tot_x + 12, tot_top - 60, size=9.5, bold=True, color=NAVY)
    draw_right(f"TSH {total_amt:,.2f}", tot_x + tot_w - 12, tot_top - 60, size=10.5, bold=True, color=NAVY)

    # ==========================================================
    # 5. SIGNATURE BLOCKS
    # ==========================================================
    sig_y = min(ty, tot_top - tot_h) - 56
    if sig_y < 90:
        sig_y = 90

    sig_w = 215.0
    left_sig_x1 = pdf.margin_left
    left_sig_x2 = left_sig_x1 + sig_w
    right_sig_x2 = pdf.margin_right
    right_sig_x1 = right_sig_x2 - sig_w

    draw_dashed_line(left_sig_x1, sig_y, left_sig_x2, sig_y)
    draw_center("Prepared By (Wholesale Sales Officer)", (left_sig_x1 + left_sig_x2) / 2.0, sig_y - 14, size=8, bold=True, color=SLATE_MUTED)

    draw_dashed_line(right_sig_x1, sig_y, right_sig_x2, sig_y)
    draw_center("Authorized Signatory & Official Stamp", (right_sig_x1 + right_sig_x2) / 2.0, sig_y - 14, size=8, bold=True, color=SLATE_MUTED)

    # Assemble single-page PDF using standard ReportPDFBuilder structure (no dark report banner)
    pdf.pages.append("".join(pdf.current_page_stream))
    page_count = len(pdf.pages)
    page_obj_ids = [3 + i for i in range(page_count)]
    content_obj_ids = [3 + page_count + i for i in range(page_count)]
    font1_id = 3 + 2 * page_count
    font2_id = font1_id + 1
    font3_id = font1_id + 2

    objects = [
        "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        f"2 0 obj\n<< /Type /Pages /Kids [{' '.join(f'{pid} 0 R' for pid in page_obj_ids)}] /Count {page_count} >>\nendobj\n",
    ]
    res_dict = f"<< /Font << /F1 {font1_id} 0 R /F2 {font2_id} 0 R /F3 {font3_id} 0 R >> >>"
    for i in range(page_count):
        objects.append(
            f"{page_obj_ids[i]} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pdf.width:.2f} {pdf.height:.2f}] "
            f"/Contents {content_obj_ids[i]} 0 R /Resources {res_dict} >>\nendobj\n"
        )
    for i in range(page_count):
        stream_data = pdf.pages[i].encode('latin-1', 'replace')
        objects.append(
            f"{content_obj_ids[i]} 0 obj\n<< /Length {len(stream_data)} >>\nstream\n{stream_data.decode('latin-1')}endstream\nendobj\n"
        )
    objects.append(f"{font1_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")
    objects.append(f"{font2_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n")
    objects.append(f"{font3_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique >>\nendobj\n")

    out = ["%PDF-1.4\n"]
    offsets = [0]
    curr_offset = len(out[0].encode('latin-1'))
    for obj in objects:
        offsets.append(curr_offset)
        curr_offset += len(obj.encode('latin-1'))
        out.append(obj)

    startxref = curr_offset
    total_objs = len(objects) + 1
    out.append(f"xref\n0 {total_objs}\n0000000000 65535 f \n")
    for off in offsets[1:]:
        out.append(f"{off:010d} 00000 n \n")
    out.append(f"trailer\n<< /Size {total_objs} /Root 1 0 R >>\nstartxref\n{startxref}\n%%EOF\n")
    return "".join(out).encode('latin-1')


def build_order_receipt_pdf(order):
    """
    Generate an official Electronic Sales Receipt PDF rendered strictly in
    Times New Roman (Standard PDF /Times-Roman, /Times-Bold, /Times-Italic).
    """
    from decimal import Decimal

    pdf = ReportPDFBuilder.__new__(ReportPDFBuilder)
    pdf.width = 595.28
    pdf.height = 841.89
    pdf.margin_left = 68.0
    pdf.margin_right = 527.28
    pdf.content_width = pdf.margin_right - pdf.margin_left  # 459.28 pt
    pdf.margin_bottom = 50.0
    pdf.pages = []
    pdf.current_page_stream = []
    pdf.cursor_y = pdf.height - 54.0
    pdf.page_number = 1

    INK = (0.06, 0.09, 0.16)        # #0f172a
    DARK = (0.15, 0.20, 0.28)       # #263347
    MUTED = (0.38, 0.44, 0.53)      # #617087
    BORDER = (0.85, 0.88, 0.92)     # #d9e0ea
    SURFACE = (0.97, 0.98, 0.99)    # #f8fafc
    EMERALD = (0.02, 0.47, 0.34)    # #057857
    WHITE = (1.0, 1.0, 1.0)

    def t_width(text, size, bold=False):
        factor = 0.52 if bold else 0.48
        return len(str(text)) * size * factor

    def draw_right(text, right_x, y, size=10, bold=False, italic=False, color=INK):
        pdf.draw_text(text, right_x - t_width(text, size, bold=bold), y, size=size, bold=bold, italic=italic, color=color)

    def draw_center(text, center_x, y, size=10, bold=False, italic=False, color=INK):
        pdf.draw_text(text, center_x - (t_width(text, size, bold=bold) / 2.0), y, size=size, bold=bold, italic=italic, color=color)

    def draw_dashed_line(x1, y1, x2, y2, color=(0.65, 0.70, 0.78), width=0.8):
        r, g, b = color
        pdf.current_page_stream.append(
            f"q [3 3] 0 d {r:.2f} {g:.2f} {b:.2f} RG {width:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S Q\n"
        )

    center_x = (pdf.margin_left + pdf.margin_right) / 2.0
    y = pdf.cursor_y

    # Outer clean receipt frame top header
    division = "Bar & Lounge Division" if order.business_unit_id == 'bar' else "Stationery & Retail Division"
    draw_center("FRINGE BUSINESS SYSTEM", center_x, y, size=16, bold=True, color=INK)
    draw_center(division, center_x, y - 18, size=10.5, bold=True, color=DARK)
    draw_center("Tanzania Revenue & Legal Compliance  |  Official Sales Receipt", center_x, y - 32, size=9, italic=True, color=MUTED)

    y -= 46
    pdf.draw_line(pdf.margin_left, y, pdf.margin_right, y, stroke_color=INK, width=1.4)
    y -= 18

    # Order Metadata Block
    dt_str = order.created_at.strftime('%d %b %Y, %H:%M') if order.created_at else ''
    cashier_user = getattr(order, 'cashier', None)
    cashier_name = f"@{cashier_user.username}" if cashier_user else "Cashier"
    cashier_full = f"{cashier_user.first_name} {cashier_user.last_name}".strip() if cashier_user else ""
    recorded_by = f"{cashier_name} ({cashier_full})" if cashier_full else cashier_name

    meta_rows = [
        ("Order Number:", f"#{order.order_number}"),
        ("Date & Time:", dt_str),
        ("Recorded By:", recorded_by),
    ]
    if order.shift_id:
        meta_rows.append(("Shift Session:", f"Shift #{order.shift_id}"))
    if getattr(order, 'branch', None):
        meta_rows.append(("Branch:", f"{order.branch.name} ({order.branch.code})"))
    if getattr(order, 'customer', None):
        meta_rows.append(("Customer:", order.customer.name))
    if getattr(order, 'tab', None):
        meta_rows.append(("Bar Tab:", order.tab.tab_name))
    if order.is_age_verified:
        meta_rows.append(("Age Compliance:", "18+ Tanzania Statutory Verified"))
    if order.status == 'VOIDED':
        meta_rows.append(("Order Status:", "VOIDED"))

    for lbl, val in meta_rows:
        pdf.draw_text(lbl, pdf.margin_left + 4, y, size=9.5, color=MUTED)
        draw_right(val, pdf.margin_right - 4, y, size=9.5, bold=True, color=INK)
        y -= 15

    y -= 6
    draw_dashed_line(pdf.margin_left, y, pdf.margin_right, y)
    y -= 18

    # Items Table Header
    col_w = [225.28, 52.0, 91.0, 91.0]
    headers = ['Item Description', 'Qty', 'Price (TSH)', 'Total (TSH)']
    aligns = ['L', 'C', 'R', 'R']

    hdr_h = 22.0
    pdf.draw_rect(pdf.margin_left, y - hdr_h, pdf.content_width, hdr_h, fill_color=INK)
    cx = pdf.margin_left
    for h_txt, w, al in zip(headers, col_w, aligns):
        if al == 'L':
            pdf.draw_text(h_txt, cx + 8, y - 14.5, size=9, bold=True, color=WHITE)
        elif al == 'C':
            draw_center(h_txt, cx + (w / 2.0), y - 14.5, size=9, bold=True, color=WHITE)
        else:
            draw_right(h_txt, cx + w - 8, y - 14.5, size=9, bold=True, color=WHITE)
        cx += w
    y -= hdr_h

    # Item Rows
    row_h = 22.0
    for itm in order.items.select_related('product').all():
        qty = Decimal(str(itm.quantity or 0))
        qty_str = str(int(qty) if qty == int(qty) else qty)
        u_price = Decimal(str(itm.unit_price or 0))
        sub = Decimal(str(itm.subtotal or 0))
        p_name = itm.product.name if itm.product else "Item"
        if itm.product and itm.product.is_pack:
            unit_lbl = itm.product.pack_name if itm.is_pack_sale else itm.product.unit_name
            if unit_lbl:
                p_name = f"{p_name} ({unit_lbl})"

        vals = [p_name[:44], qty_str, f"{u_price:,.2f}", f"{sub:,.2f}"]
        cx = pdf.margin_left
        for ci, (val, w, al) in enumerate(zip(vals, col_w, aligns)):
            is_bold = ci in (0, 3)
            if al == 'L':
                pdf.draw_text(val, cx + 8, y - 14.5, size=9.5, bold=is_bold, color=INK)
            elif al == 'C':
                draw_center(val, cx + (w / 2.0), y - 14.5, size=9.5, bold=is_bold, color=DARK)
            else:
                draw_right(val, cx + w - 8, y - 14.5, size=9.5, bold=is_bold, color=INK)
            cx += w
        pdf.draw_line(pdf.margin_left, y - row_h, pdf.margin_right, y - row_h, stroke_color=BORDER, width=0.6)
        y -= row_h

    y -= 16

    # Totals Summary Box
    subtotal_val = Decimal(str(order.subtotal or order.final_amount or 0))
    discount_val = Decimal(str(order.discount_amount or 0))
    final_val = Decimal(str(order.final_amount or 0))

    tot_h = 68.0 if discount_val > 0 else 54.0
    pdf.draw_rect(pdf.margin_left, y - tot_h, pdf.content_width, tot_h, fill_color=SURFACE, stroke_color=BORDER, stroke_width=0.8)

    ty = y - 18
    pdf.draw_text("Subtotal:", pdf.margin_left + 12, ty, size=10, color=MUTED)
    draw_right(f"TSH {subtotal_val:,.2f}", pdf.margin_right - 12, ty, size=10, color=DARK)
    ty -= 15

    if discount_val > 0:
        pdf.draw_text("Discount:", pdf.margin_left + 12, ty, size=10, color=MUTED)
        draw_right(f"- TSH {discount_val:,.2f}", pdf.margin_right - 12, ty, size=10, color=DARK)
        ty -= 15

    pdf.draw_line(pdf.margin_left + 12, ty + 6, pdf.margin_right - 12, ty + 6, stroke_color=BORDER, width=0.8)
    pdf.draw_text("Total Amount Due:", pdf.margin_left + 12, ty - 8, size=11.5, bold=True, color=INK)
    draw_right(f"TSH {final_val:,.2f}", pdf.margin_right - 12, ty - 8, size=12, bold=True, color=EMERALD)

    y -= (tot_h + 22)

    # Payments Recorded
    pdf.draw_text("Payments Recorded:", pdf.margin_left + 4, y, size=10, bold=True, color=INK)
    y -= 16
    payments = list(order.payments.all())
    if payments:
        for p in payments:
            method_str = str(p.payment_method or '').replace('_', ' ')
            ref_str = f"  (Ref: {p.reference})" if p.reference else ""
            pdf.draw_text(f"{method_str}{ref_str}", pdf.margin_left + 4, y, size=9.5, color=DARK)
            draw_right(f"TSH {Decimal(str(p.amount or 0)):,.2f}", pdf.margin_right - 4, y, size=9.5, bold=True, color=INK)
            y -= 14
    else:
        pdf.draw_text("No payment records attached.", pdf.margin_left + 4, y, size=9, italic=True, color=MUTED)
        y -= 14

    # Footer Notice
    y -= 24
    draw_dashed_line(pdf.margin_left, y, pdf.margin_right, y)
    draw_center("Thank you for your business!", center_x, y - 18, size=10, bold=True, color=INK)
    draw_center("Fringe Investment Company Limited  |  Official Electronic Receipt (TSH)", center_x, y - 32, size=8.5, italic=True, color=MUTED)

    # Assemble PDF with Times New Roman Standard-14 Fonts (/Times-Roman, /Times-Bold, /Times-Italic)
    pdf.pages.append("".join(pdf.current_page_stream))
    page_count = len(pdf.pages)
    page_obj_ids = [3 + i for i in range(page_count)]
    content_obj_ids = [3 + page_count + i for i in range(page_count)]
    font1_id = 3 + 2 * page_count
    font2_id = font1_id + 1
    font3_id = font1_id + 2

    objects = [
        "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        f"2 0 obj\n<< /Type /Pages /Kids [{' '.join(f'{pid} 0 R' for pid in page_obj_ids)}] /Count {page_count} >>\nendobj\n",
    ]
    res_dict = f"<< /Font << /F1 {font1_id} 0 R /F2 {font2_id} 0 R /F3 {font3_id} 0 R >> >>"
    for i in range(page_count):
        objects.append(
            f"{page_obj_ids[i]} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pdf.width:.2f} {pdf.height:.2f}] "
            f"/Contents {content_obj_ids[i]} 0 R /Resources {res_dict} >>\nendobj\n"
        )
    for i in range(page_count):
        stream_data = pdf.pages[i].encode('latin-1', 'replace')
        objects.append(
            f"{content_obj_ids[i]} 0 obj\n<< /Length {len(stream_data)} >>\nstream\n{stream_data.decode('latin-1')}endstream\nendobj\n"
        )
    # Times New Roman Standard-14 PDF Type1 Fonts
    objects.append(f"{font1_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman >>\nendobj\n")
    objects.append(f"{font2_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Times-Bold >>\nendobj\n")
    objects.append(f"{font3_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Times-Italic >>\nendobj\n")

    out = ["%PDF-1.4\n"]
    offsets = [0]
    curr_offset = len(out[0].encode('latin-1'))
    for obj in objects:
        offsets.append(curr_offset)
        curr_offset += len(obj.encode('latin-1'))
        out.append(obj)

    startxref = curr_offset
    total_objs = len(objects) + 1
    out.append(f"xref\n0 {total_objs}\n0000000000 65535 f \n")
    for off in offsets[1:]:
        out.append(f"{off:010d} 00000 n \n")
    out.append(f"trailer\n<< /Size {total_objs} /Root 1 0 R >>\nstartxref\n{startxref}\n%%EOF\n")
    return "".join(out).encode('latin-1')



