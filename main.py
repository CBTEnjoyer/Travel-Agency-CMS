import sys
import os
import tempfile
from PyQt5.QtWidgets import (
    QApplication, QWidget, QTabWidget, QVBoxLayout, QFormLayout,
    QLineEdit, QTextEdit, QSpinBox, QDateEdit, QPushButton, QGroupBox,
    QRadioButton, QMessageBox, QFileDialog, QLabel, QButtonGroup, QHBoxLayout,
    QFrame, QScrollArea
)
from PyQt5.QtCore import QDate, Qt
from fpdf import FPDF
from fpdf.enums import XPos, YPos
import re

ASSETS_PATH = os.path.join(os.path.dirname(__file__), "assets")
LOGO_PATH = os.path.join(ASSETS_PATH, "logo.png")
DEJAVU_REGULAR = os.path.join(ASSETS_PATH, "DejaVuSans.ttf")
DEJAVU_BOLD = os.path.join(ASSETS_PATH, "DejaVuSans-Bold.ttf")
DEJAVU_ITALIC = os.path.join(ASSETS_PATH, "DejaVuSans-Oblique.ttf")

file_version_counter = 1
last_used_filename = ""

def add_dejavu_fonts(pdf: FPDF):
    if os.path.exists(DEJAVU_REGULAR) and os.path.exists(DEJAVU_BOLD) and os.path.exists(DEJAVU_ITALIC):
        try:
            pdf.add_font("DejaVu", "", DEJAVU_REGULAR)
            pdf.add_font("DejaVu", "B", DEJAVU_BOLD)
            pdf.add_font("DejaVu", "I", DEJAVU_ITALIC)
            return "DejaVu"
        except Exception:
            pass
    return "Helvetica"

def safe_float(text: str, default: float = 0.0) -> float:
    if not text:
        return default
    text = text.strip().replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return default

def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "", name).strip()

class PDFPreview(QWidget):
    def __init__(self, pdf_path, save_callback=None):
        super().__init__()
        self.setWindowTitle("Podgląd PDF")
        self.setGeometry(150, 150, 600, 400)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        info = QLabel(f"Podgląd pliku: {pdf_path}\n\n"
                      "UWAGA: W tej wersji podgląd to tylko ścieżka. "
                      "Możesz otworzyć PDF w zewnętrznym viewerze.")
        info.setWordWrap(True)
        layout.addWidget(info)

        btn_layout = QHBoxLayout()
        btn_open = QPushButton("Otwórz PDF")
        btn_open.clicked.connect(lambda: self.open_pdf(pdf_path))
        btn_layout.addWidget(btn_open)
        
        btn_save = QPushButton("Zapisz jako…")
        btn_save.clicked.connect(lambda: self.save_as(pdf_path, save_callback))
        btn_layout.addWidget(btn_save)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def open_pdf(self, pdf_path):
        try:
            os.startfile(pdf_path)
        except:
            QMessageBox.information(self, "Informacja", f"Ścieżka do pliku: {pdf_path}")

    def save_as(self, pdf_path, callback):
        global last_used_filename
        filename, _ = QFileDialog.getSaveFileName(self, "Zapisz PDF", "dokument.pdf", "PDF Files (*.pdf)")
        if filename:
            try:
                with open(pdf_path, "rb") as fsrc, open(filename, "wb") as fdst:
                    fdst.write(fsrc.read())
                last_used_filename = filename
                QMessageBox.information(self, "Sukces", f"Zapisano plik: {filename}")
                if callback:
                    callback(filename)
            except Exception as e:
                QMessageBox.critical(self, "Błąd", f"Nie udało się zapisać: {e}")

class TravelCMSPro(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Travel CMS Pro - NOVA Podróże")
        self.setGeometry(100, 100, 900, 700)

        # Prosty styl podstawowy
        self.setStyleSheet("""
            QWidget {
                font-family: Arial;
                font-size: 11px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ccc;
                border-radius: 5px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Prosty nagłówek
        header = QLabel("Travel CMS Pro - NOVA Podróże")
        header.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        self.hotel_groups = []
        self.selected_offer = {}
        self.hotel_radio_group = QButtonGroup()

        self.create_offer_tab()
        self.create_reservation_tab()

        self.tabs.setTabEnabled(1, False)
        self.setLayout(layout)

    def create_offer_tab(self):
        self.offer_tab = QWidget()
        self.tabs.addTab(self.offer_tab, "Oferta - Hotele")

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)

        # Dane klienta
        client_group = QGroupBox("Dane klienta")
        client_layout = QFormLayout()
        self.client_name = QLineEdit()
        self.client_email = QLineEdit()
        self.num_people = QSpinBox(); self.num_people.setMinimum(1); self.num_people.setMaximum(20)
        self.num_rooms = QSpinBox(); self.num_rooms.setMinimum(1); self.num_rooms.setMaximum(10)
        self.checkin_date = QDateEdit(); self.checkin_date.setCalendarPopup(True); self.checkin_date.setDate(QDate.currentDate())
        self.checkout_date = QDateEdit(); self.checkout_date.setCalendarPopup(True); self.checkout_date.setDate(QDate.currentDate().addDays(7))
        
        client_layout.addRow("Imię i nazwisko:", self.client_name)
        client_layout.addRow("Email:", self.client_email)
        client_layout.addRow("Ilość osób:", self.num_people)
        client_layout.addRow("Ilość pokojów:", self.num_rooms)
        client_layout.addRow("Data zameldowania:", self.checkin_date)
        client_layout.addRow("Data wymeldowania:", self.checkout_date)
        client_group.setLayout(client_layout)
        main_layout.addWidget(client_group)

        # Hotele
        hotels_label = QLabel("Hotele:")
        hotels_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        main_layout.addWidget(hotels_label)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        self.hotels_container = QVBoxLayout()
        scroll_widget.setLayout(self.hotels_container)
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll)
        
        btn_add = QPushButton("Dodaj hotel")
        btn_add.clicked.connect(self.add_hotel_fields)
        main_layout.addWidget(btn_add)

        # Dane agenta
        agent_group = QGroupBox("Dane agenta")
        agent_layout = QFormLayout()
        self.agent_name = QLineEdit()
        self.agent_email = QLineEdit()
        self.agent_phone = QLineEdit()
        
        agent_layout.addRow("Agent:", self.agent_name)
        agent_layout.addRow("Email:", self.agent_email)
        agent_layout.addRow("Telefon:", self.agent_phone)
        agent_group.setLayout(agent_layout)
        main_layout.addWidget(agent_group)

        # Przyciski
        btn_layout = QHBoxLayout()
        self.generate_offer_btn = QPushButton("Generuj ofertę PDF")
        self.generate_offer_btn.clicked.connect(self.generate_offer_pdf)
        
        self.confirm_offer_btn = QPushButton("Potwierdź ofertę")
        self.confirm_offer_btn.clicked.connect(self.confirm_offer)
        
        btn_layout.addWidget(self.generate_offer_btn)
        btn_layout.addWidget(self.confirm_offer_btn)
        main_layout.addLayout(btn_layout)

        self.offer_tab.setLayout(main_layout)
        self.add_hotel_fields()

    def add_hotel_fields(self):
        group = QGroupBox(f"Hotel {len(self.hotel_groups)+1}")
        layout = QFormLayout()

        radio = QRadioButton("Wybierz ten hotel")
        self.hotel_radio_group.addButton(radio)

        name = QLineEdit()
        address = QLineEdit()
        stars = QSpinBox(); stars.setRange(1, 5); stars.setValue(4)
        price = QLineEdit(); price.setPlaceholderText("0.00")
        tax = QLineEdit(); tax.setPlaceholderText("0.00")
        comment = QTextEdit()
        comment.setMaximumHeight(60)

        layout.addRow(radio)
        layout.addRow("Nazwa:", name)
        layout.addRow("Adres:", address)
        layout.addRow("Gwiazdki:", stars)
        layout.addRow("Cena/doba:", price)
        layout.addRow("Podatek/doba:", tax)
        layout.addRow("Komentarz:", comment)

        btn_remove = QPushButton("Usuń hotel")
        btn_remove.clicked.connect(lambda: self.remove_hotel_fields(group))
        layout.addRow(btn_remove)

        group.setLayout(layout)
        self.hotels_container.addWidget(group)

        self.hotel_groups.append({
            "group": group, "radio": radio,
            "name": name, "address": address,
            "stars": stars, "price": price, "tax": tax, "comment": comment
        })

    def remove_hotel_fields(self, group):
        for h in self.hotel_groups:
            if h["group"] == group:
                self.hotel_groups.remove(h)
                group.setParent(None)
                break
        for i, h in enumerate(self.hotel_groups, 1):
            h["group"].setTitle(f"Hotel {i}")

    def create_reservation_tab(self):
        self.reservation_tab = QWidget()
        self.tabs.addTab(self.reservation_tab, "Rezerwacja")

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)

        summary_group = QGroupBox("Podsumowanie oferty")
        summary_layout = QFormLayout()
        self.summary_label = QLabel("Brak potwierdzonej oferty")
        self.summary_label.setWordWrap(True)
        summary_layout.addRow(self.summary_label)
        summary_group.setLayout(summary_layout)
        layout.addWidget(summary_group)

        payment_group = QGroupBox("Dane płatności")
        payment_layout = QFormLayout()
        self.payment_amount = QLineEdit()
        self.payment_method = QLineEdit()
        payment_layout.addRow("Kwota PLN:", self.payment_amount)
        payment_layout.addRow("Metoda płatności:", self.payment_method)
        payment_group.setLayout(payment_layout)
        layout.addWidget(payment_group)

        btn_layout = QHBoxLayout()
        self.generate_confirmation_btn = QPushButton("Generuj potwierdzenie")
        self.generate_confirmation_btn.clicked.connect(self.generate_confirmation_pdf)
        
        self.generate_voucher_btn = QPushButton("Generuj voucher")
        self.generate_voucher_btn.clicked.connect(self.generate_voucher_pdf)
        
        btn_layout.addWidget(self.generate_confirmation_btn)
        btn_layout.addWidget(self.generate_voucher_btn)
        layout.addLayout(btn_layout)

        self.reservation_tab.setLayout(layout)

    def validate_offer(self):
        if not self.client_name.text().strip():
            QMessageBox.warning(self, "Błąd", "Imię i nazwisko klienta są wymagane.")
            return False
        if not self.agent_name.text().strip():
            QMessageBox.warning(self, "Błąd", "Agent jest wymagany.")
            return False
        if not self.hotel_groups:
            QMessageBox.warning(self, "Błąd", "Dodaj przynajmniej jeden hotel.")
            return False
        if self.checkin_date.date() >= self.checkout_date.date():
            QMessageBox.warning(self, "Błąd", "Data wymeldowania musi być późniejsza.")
            return False
        return True

    def generate_offer_pdf(self):
        if not self.validate_offer():
            return

        pdf = FPDF()
        pdf.add_page()
        font_name = add_dejavu_fonts(pdf)

        # Nagłówek
        if os.path.exists(LOGO_PATH):
            pdf.image(LOGO_PATH, 10, 8, 30)
        pdf.set_font(font_name, "B", 16)
        pdf.cell(0, 10, "Oferta hotelowa", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(10)

        # Dane klienta
        nights = self.checkin_date.date().daysTo(self.checkout_date.date())
        pdf.set_font(font_name, "B", 12)
        pdf.cell(0, 8, "Dane klienta:", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font(font_name, "", 10)
        
        client_data = [
            ["Imię i nazwisko", self.client_name.text()],
            ["Email", self.client_email.text()],
            ["Ilość osób", str(self.num_people.value())],
            ["Ilość pokojów", str(self.num_rooms.value())],
            ["Okres pobytu", f"{self.checkin_date.date().toString('yyyy-MM-dd')} - {self.checkout_date.date().toString('yyyy-MM-dd')} ({nights} nocy)"]
        ]
        
        col_width = 80
        for row in client_data:
            pdf.set_font(font_name, "B", 10)
            pdf.cell(col_width, 6, row[0], border=0)
            pdf.set_font(font_name, "", 10)
            pdf.cell(0, 6, row[1], border=0, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(5)

        # Tabela hoteli
        pdf.set_font(font_name, "B", 12)
        pdf.cell(0, 8, "Hotele:", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(3)
        
        # Nagłówki tabeli
        col_widths = [70, 20, 25, 25, 25]
        pdf.set_fill_color(200, 200, 200)
        pdf.set_font(font_name, "B", 9)
        
        pdf.cell(col_widths[0], 6, "Hotel", border=1, fill=True)
        pdf.cell(col_widths[1], 6, "Gwiazdki", border=1, fill=True, align='C')
        pdf.cell(col_widths[2], 6, "Cena", border=1, fill=True, align='R')
        pdf.cell(col_widths[3], 6, "Podatek", border=1, fill=True, align='R')
        pdf.cell(col_widths[4], 6, "Suma", border=1, fill=True, align='R', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        
        pdf.set_font(font_name, "", 9)
        
        for h in self.hotel_groups:
            price = safe_float(h['price'].text())
            tax = safe_float(h['tax'].text())
            total = (price + tax) * nights * self.num_rooms.value()
            
            hotel_name = h['name'].text()
            if len(hotel_name) > 25:
                hotel_name = hotel_name[:22] + "..."
                
            pdf.cell(col_widths[0], 6, hotel_name, border=1)
            pdf.cell(col_widths[1], 6, str(h['stars'].value()), border=1, align='C')
            pdf.cell(col_widths[2], 6, f"{price:.2f}", border=1, align='R')
            pdf.cell(col_widths[3], 6, f"{tax:.2f}", border=1, align='R')
            pdf.cell(col_widths[4], 6, f"{total:.2f}", border=1, align='R', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            
            comment = h['comment'].toPlainText()
            if comment:
                if len(comment) > 60:
                    comment = comment[:57] + "..."
                pdf.set_font(font_name, "I", 8)
                pdf.cell(0, 4, f"Komentarz: {comment}", border=0, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
                pdf.set_font(font_name, "", 9)
            
            pdf.ln(2)
        
        pdf.ln(5)
        
        # Dane agenta
        pdf.set_font(font_name, "B", 12)
        pdf.cell(0, 8, "Dane agenta:", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font(font_name, "", 10)
        
        agent_data = [
            ["Agent", self.agent_name.text()],
            ["Email", self.agent_email.text()],
            ["Telefon", self.agent_phone.text()]
        ]
        
        for row in agent_data:
            pdf.set_font(font_name, "B", 10)
            pdf.cell(col_width, 6, row[0], border=0)
            pdf.set_font(font_name, "", 10)
            pdf.cell(0, 6, row[1], border=0, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        # Zapisz plik
        global file_version_counter, last_used_filename
        client_name = sanitize_filename(self.client_name.text()) or "Oferta"
        filename = f"{client_name}_Oferta.pdf" if file_version_counter == 1 else f"{client_name}_Oferta_V{file_version_counter}.pdf"
        
        tmpfile = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        pdf.output(tmpfile.name)
        tmpfile.close()
        
        last_used_filename = filename
        preview = PDFPreview(tmpfile.name)
        preview.show()

    def confirm_offer(self):
        if not self.validate_offer():
            return

        chosen = None
        for h in self.hotel_groups:
            if h["radio"].isChecked():
                chosen = h
                break
        if not chosen:
            QMessageBox.warning(self, "Błąd", "Wybierz hotel do rezerwacji.")
            return

        nights = self.checkin_date.date().daysTo(self.checkout_date.date())
        price = safe_float(chosen["price"].text())
        tax = safe_float(chosen["tax"].text())
        total = (price + tax) * nights * self.num_rooms.value()

        self.selected_offer = {
            "client": self.client_name.text(),
            "email": self.client_email.text(),
            "checkin": self.checkin_date.date(),
            "checkout": self.checkout_date.date(),
            "nights": nights,
            "people": self.num_people.value(),
            "rooms": self.num_rooms.value(),
            "hotel": chosen["name"].text(),
            "address": chosen["address"].text(),
            "stars": chosen["stars"].value(),
            "price": price,
            "tax": tax,
            "total": total,
            "comment": chosen["comment"].toPlainText(),
            "agent": self.agent_name.text(),
            "agent_email": self.agent_email.text(),
            "agent_phone": self.agent_phone.text()
        }

        summary_text = (f"Klient: {self.selected_offer['client']}\n"
                       f"Hotel: {self.selected_offer['hotel']}\n"
                       f"Okres: {self.selected_offer['checkin'].toString('yyyy-MM-dd')} - "
                       f"{self.selected_offer['checkout'].toString('yyyy-MM-dd')} "
                       f"({self.selected_offer['nights']} nocy)\n"
                       f"Suma: {self.selected_offer['total']:.2f} PLN")
        self.summary_label.setText(summary_text)
        self.payment_amount.setText(f"{self.selected_offer['total']:.2f}")

        QMessageBox.information(self, "Sukces", "Oferta potwierdzona.")
        self.tabs.setTabEnabled(1, True)
        self.tabs.setCurrentIndex(1)

    def generate_confirmation_pdf(self):
        if not self.selected_offer:
            QMessageBox.warning(self, "Błąd", "Brak potwierdzonej oferty.")
            return

        pdf = FPDF()
        pdf.add_page()
        font_name = add_dejavu_fonts(pdf)
        
        pdf.set_font(font_name, "B", 16)
        pdf.cell(0, 10, "Potwierdzenie rezerwacji", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(10)

        s = self.selected_offer
        pdf.set_font(font_name, "", 10)
        
        reservation_data = [
            ["Klient", s['client']],
            ["Email", s['email']],
            ["Hotel", f"{s['hotel']}, {s['address']}"],
            ["Standard", f"{s['stars']} gwiazdek"],
            ["Okres pobytu", f"{s['checkin'].toString('yyyy-MM-dd')} - {s['checkout'].toString('yyyy-MM-dd')} ({s['nights']} nocy)"],
            ["Ilość osób", str(s['people'])],
            ["Ilość pokojów", str(s['rooms'])],
            ["Suma", f"{s['total']:.2f} PLN"],
            ["Komentarz", s['comment'] or "Brak"]
        ]
        
        col_width = 60
        for row in reservation_data:
            pdf.set_font(font_name, "B", 10)
            pdf.cell(col_width, 6, row[0], border=0)
            pdf.set_font(font_name, "", 10)
            pdf.multi_cell(0, 6, row[1], border=0)
            pdf.ln(1)

        # Zapisz plik
        client_name = sanitize_filename(self.selected_offer['client']) or "Potwierdzenie"
        filename = f"{client_name}_Potwierdzenie.pdf"
        
        tmpfile = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        pdf.output(tmpfile.name)
        tmpfile.close()
        
        preview = PDFPreview(tmpfile.name)
        preview.show()

    def generate_voucher_pdf(self):
        if not self.selected_offer:
            QMessageBox.warning(self, "Błąd", "Brak potwierdzonej oferty.")
            return

        pdf = FPDF()
        pdf.add_page()
        font_name = add_dejavu_fonts(pdf)
        
        pdf.set_font(font_name, "B", 20)
        pdf.cell(0, 15, "VOUCHER HOTELOWY", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(15)
        
        s = self.selected_offer
        pdf.set_font(font_name, "", 12)
        
        voucher_data = [
            ["Voucher nr", f"{QDate.currentDate().toString('yyyyMMdd')}-{hash(s['client']) % 10000:04d}"],
            ["Imię i nazwisko", s['client']],
            ["Hotel", s['hotel']],
            ["Adres", s['address']],
            ["Standard", f"{s['stars']} gwiazdki"],
            ["Data zameldowania", s['checkin'].toString('yyyy-MM-dd')],
            ["Data wymeldowania", s['checkout'].toString('yyyy-MM-dd')],
            ["Ilość nocy", str(s['nights'])],
            ["Ilość osób", str(s['people'])],
            ["Ilość pokojów", str(s['rooms'])],
            ["Świadczenia", "Śniadanie w cenie" if s['stars']>=4 else "Bez posiłków"],
            ["Wartość vouchera", f"{s['total']:.2f} PLN"]
        ]
        
        col_width = 80
        for row in voucher_data:
            pdf.set_font(font_name, "B", 12)
            pdf.cell(col_width, 8, row[0], border=0)
            pdf.set_font(font_name, "", 12)
            pdf.cell(0, 8, row[1], border=0, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        # Zapisz plik
        client_name = sanitize_filename(self.selected_offer['client']) or "Voucher"
        filename = f"{client_name}_Voucher.pdf"
        
        tmpfile = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        pdf.output(tmpfile.name)
        tmpfile.close()
        
        preview = PDFPreview(tmpfile.name)
        preview.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TravelCMSPro()
    window.show()
    sys.exit(app.exec())