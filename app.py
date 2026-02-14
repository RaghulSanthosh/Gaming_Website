import streamlit as st
import pandas as pd
import sqlite3
import json
import plotly.express as px
from datetime import datetime
from fpdf import FPDF, XPos, YPos
import os
import base64
from PIL import Image
import io
import streamlit.components.v1 as components

# ==========================================
# CONFIGURATION & CONSTANTS
# ==========================================
DB_NAME = "gaming_zone.db"
SETTINGS_FILE = "settings.json"
DEFAULT_SETTINGS = {
    "business_name": "Black Arena Gaming Zone",
    "address": "123 Gaming Street, Esports City",
    "phone": "+1 234 567 890",
    "email": "contact@blackarena.com",
    "gst_number": "N/A",
    "pricing": {
        "PC": 50,
        "PS5": 100,
        "VR": 200,
        "Racing Simulator": 150
    },
    "glow_intensity": 15,
    "dark_mode": "Pure Black",
    "logo_path": None,
    "watermark_path": None
}

# ==========================================
# DATABASE & STORAGE INITIALIZATION
# ==========================================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS bills
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  date TEXT,
                  customer_name TEXT,
                  phone TEXT,
                  game_type TEXT,
                  hours REAL,
                  rate REAL,
                  total_amount REAL)''')
    conn.commit()
    conn.close()

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r") as f:
            return json.load(f)
    return DEFAULT_SETTINGS

def save_settings(settings):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings, f)

# Initialize Session State
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'bill_form_id' not in st.session_state:
    st.session_state.bill_form_id = 0

settings = load_settings()
init_db()

# ==========================================
# CUSTOM CSS & THEMING
# ==========================================
def get_base64_of_bin_file(bin_file):
    if bin_file and os.path.exists(bin_file):
        with open(bin_file, 'rb') as f:
            data = f.read()
        return base64.b64encode(data).decode()
    return None

def apply_custom_css():
    bg_color = "#000000" if settings.get("dark_mode") == "Pure Black" else "#121212"
    glow_color = f"rgba(255, 255, 255, {settings.get('glow_intensity', 15) / 100})"
    
    watermark_css = ""
    if settings.get("watermark_path"):
        bin_str = get_base64_of_bin_file(settings.get("watermark_path"))
        if bin_str:
            watermark_css = f"""
            .stApp {{
                background-image: url("data:image/png;base64,{bin_str}");
                background-repeat: no-repeat;
                background-attachment: fixed;
                background-position: center;
                background-size: 40%;
                opacity: 1;
            }}
            .stApp > div {{
                background-color: transparent !important;
            }}
            """

    st.markdown(f"""
        <style>
        {watermark_css}
        /* Main Theme */
        .stApp {{
            background-color: {bg_color};
            color: white;
        }}
        
        .block-container {{
            padding-top: 2rem !important;
            padding-bottom: 0rem !important;
        }}
        
        /* Sidebar */
        [data-testid="stSidebar"] {{
            background-color: #0a0a0a;
            border-right: 1px solid #333;
        }}
        
        /* Buttons */
        div.stButton > button, .print-btn {{
            background-color: white !important;
            color: black !important;
            border: none !important;
            padding: 10px 24px !important;
            font-weight: bold !important;
            border-radius: 4px !important;
            transition: all 0.3s ease-in-out !important;
            width: 100%;
            text-decoration: none !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            font-family: 'Inter', sans-serif !important;
        }}
        
        div.stButton > button:hover, .print-btn:hover {{
            background-color: white !important;
            transform: scale(1.05) !important;
            box-shadow: 0 0 {settings.get('glow_intensity', 15)}px {glow_color} !important;
            color: black !important;
        }}
        
        /* Cards */
        .premium-card {{
            background-color: #0a0a0a;
            border: 1px solid #333;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
            transition: all 0.3s ease-in-out;
        }}
        
        .premium-card:hover {{
            border-color: white;
            box-shadow: 0 0 {settings.get('glow_intensity', 15)}px {glow_color};
        }}
        
        /* Input Fields */
        div[data-baseweb="input"], div[data-baseweb="select"], div[data-baseweb="textarea"] {{
            background-color: transparent !important;
            border: 1px solid #333 !important;
            border-radius: 8px !important;
            transition: all 0.3s ease !important;
            color: white !important;
        }}

        div[data-baseweb="input"]:hover, div[data-baseweb="select"]:hover, div[data-baseweb="textarea"]:hover {{
            background-color: transparent !important;
            border-color: #333 !important;
        }}
        
        /* Remove internal borders and padding issues */
        .stTextInput input, .stNumberInput input, .stSelectbox div {{
            background-color: transparent !important;
            color: white !important;
        }}

        /* Aggressively remove red borders and outlines for EVERY state */
        [data-baseweb="input"], [data-baseweb="select"], [data-baseweb="textarea"], div.stTextInput input {{
            outline: none !important;
            box-shadow: none !important;
        }}
        .st-ed, .st-ee, .st-ef, .st-eg, .st-ah, .st-ai {{
            border-color: #333 !important;
        }}
        :invalid, :focus {{
            box-shadow: none !important;
            border-color: #ffffff !important;
        }}
        /* Universal rule to hide ALL hint/instruction/press enter texts */
        [data-testid="stInputInstructions"], 
        [data-testid="stWidgetInstructions"], 
        .st-emotion-cache-1vt76ie, 
        .st-emotion-cache-1p26uup,
        .st-emotion-cache-1v0vbhg,
        .st-emotion-cache-1q887ol,
        .st-emotion-cache-v6hsnx,
        .st-emotion-cache-162963g,
        .st-emotion-cache-1v0vbhg,
        div:has(> small),
        small,
        span:has(> small),
        div[data-testid="stInputInstructions"] > span,
        div[data-testid="stInputInstructions"] > div,
        div:hover > [data-testid="stInputInstructions"],
        div:focus-within > [data-testid="stInputInstructions"],
        .stTextInput:hover [data-testid="stInputInstructions"],
        .stNumberInput:hover [data-testid="stInputInstructions"] {{
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
            width: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            font-size: 0 !important;
            line-height: 0 !important;
            opacity: 0 !important;
            pointer-events: none !important;
            position: absolute !important;
        }}

        /* Style the dropdown list */
        ul[role="listbox"] {{
            background-color: #0d0d0d !important;
            border: 1px solid #444 !important;
            color: white !important;
        }}
        
        ul[role="listbox"] li:hover {{
            background-color: #222 !important;
        }}

        /* Separate and Align the eye icon OUTSIDE */
        button[aria-label="Show password"], button[aria-label="Hide password"] {{
            position: absolute !important;
            right: -45px !important;
            top: 50% !important;
            transform: translateY(-50%) !important;
            background-color: #0d0d0d !important;
            border: 1px solid #333 !important;
            border-radius: 6px !important;
            width: 36px !important;
            height: 36px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            color: white !important;
            z-index: 100 !important;
            margin-right: 0 !important;
        }}
        
        div[data-baseweb="input"] {{
            position: relative !important;
            overflow: visible !important;
            display: flex !important;
            align-items: center !important;
            padding-right: 0 !important;
        }}
        
        div[data-baseweb="input"] input {{
            padding-right: 10px !important;
        }}

        /* Headings */
        h1, h2, h3 {{
            color: white !important;
            font-family: 'Inter', sans-serif;
            font-weight: 800 !important;
            text-transform: uppercase;
            letter-spacing: 2px;
        }}
        
        /* Tables */
        .stDataFrame {{
            border: 1px solid #333 !important;
            border-radius: 10px !important;
        }}
        
        /* Premium Table Design */
        .modern-table-container {{
            background-color: #0a0a0a;
            border: 1px solid #222;
            border-radius: 12px;
            padding: 10px;
            margin-top: 20px;
        }}
        
        .modern-table {{
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            color: #ddd;
        }}
        
        .modern-table th {{
            background-color: #111;
            color: #ffffff;
            font-weight: 800;
            text-transform: uppercase;
            font-size: 0.75rem;
            letter-spacing: 1.5px;
            padding: 16px;
            text-align: left;
            border-bottom: 1px solid #333;
        }}
        
        .modern-table td {{
            padding: 16px;
            border-bottom: 1px solid #1a1a1a;
            font-size: 0.9rem;
            transition: all 0.2s ease;
        }}
        
        .modern-table tr:last-child td {{
            border-bottom: none;
        }}
        
        .modern-table tr:hover td {{
            background-color: #161616;
            color: #fff;
        }}
        
        .game-badge {{
            padding: 4px 10px;
            border-radius: 4px;
            background: #222;
            border: 1px solid #444;
            font-size: 0.75rem;
            font-weight: bold;
            color: white;
            text-transform: uppercase;
        }}
        
        /* Premium Form Card */
        [data-testid="stForm"], .premium-form-card {{
            background-color: #0d0d0d !important;
            border: 1px solid #222 !important;
            border-radius: 15px !important;
            padding: 40px !important;
            box-shadow: 0 4px 15px rgba(0,0,0,0.5) !important;
        }}
        
        .premium-form-card:hover {{
            border-color: #555 !important;
        }}
        
        [data-testid="stForm"]:hover {{
            border-color: #555 !important;
        }}
        </style>
    """, unsafe_allow_html=True)

# ==========================================
# AUTHENTICATION
# ==========================================
def login_page():
    st.markdown("<div style='height: 100px;'></div>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center; color: white; font-size: 3em; margin-bottom: 0;'>BLACK ARENA</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #555; font-weight: bold; letter-spacing: 5px; margin-bottom: 40px;'>GAMING ZONE MANAGEMENT SYSTEM</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown('<div style="height: 20px;"></div>', unsafe_allow_html=True)
        # Use a proper container for the card effect
        with st.container(border=True):
            username = st.text_input("Username", placeholder="Username")
            password = st.text_input("Password", type="password", placeholder="Password")
            st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)
            col_btn_1, col_btn_2, col_btn_3 = st.columns([1, 1.2, 1])
            with col_btn_2:
                if st.button("SIGN IN", use_container_width=True):
                    if username == "admin" and password == "admin123":
                        st.session_state.authenticated = True
                        st.rerun()
                    else:
                        st.error("Invalid credentials")

# ==========================================
# UTILITY FUNCTIONS
# ==========================================
def save_bill_to_db(data):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO bills (date, customer_name, phone, game_type, hours, rate, total_amount) VALUES (?, ?, ?, ?, ?, ?, ?)",
              (data['date'], data['customer_name'], data['phone'], data['game_type'], data['hours'], data['rate'], data['total_amount']))
    conn.commit()
    conn.close()

def generate_pdf(bill_data):
    pdf = FPDF()
    pdf.add_page()
    
    # Header
    pdf.set_fill_color(0, 0, 0)
    pdf.rect(0, 0, 210, 40, 'F')
    
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 24)
    pdf.cell(0, 20, settings['business_name'].upper(), align='C', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 5, f"{settings['address']} | {settings['phone']}", align='C', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.set_text_color(0, 0, 0)
    pdf.ln(20)
    
    # Bill Details
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, f"INVOICE", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 8, f"Date: {bill_data['date']}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.cell(0, 8, f"Customer: {bill_data['customer_name']}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.cell(0, 8, f"Phone: {bill_data['phone']}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(10)
    
    # Table Header
    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(80, 10, "Description", 1, align='C', fill=True)
    pdf.cell(30, 10, "Rate", 1, align='C', fill=True)
    pdf.cell(30, 10, "Hours", 1, align='C', fill=True)
    pdf.cell(50, 10, "Total", 1, align='C', fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    # Table Row
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(80, 10, f"Game Session: {bill_data['game_type']}", 1)
    pdf.cell(30, 10, f"{bill_data['rate']}", 1, align='C')
    pdf.cell(30, 10, f"{bill_data['hours']}", 1, align='C')
    pdf.cell(50, 10, f"INR {bill_data['total_amount']}", 1, align='C', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    # Total
    pdf.ln(10)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(140, 10, "GRAND TOTAL", align='R')
    pdf.cell(50, 10, f"INR {bill_data['total_amount']}", 1, align='C', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    pdf.ln(20)
    pdf.set_font("Helvetica", "I", 10)
    pdf.cell(0, 10, "Thank you for gaming with us! Visit again.", align='C', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    
    # Return as bytes
    return bytes(pdf.output())

# ==========================================
# PAGES
# ==========================================

def page_dashboard():
    st.title("🚀 Revenue Dashboard")
    
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM bills", conn)
    conn.close()
    
    if df.empty:
        st.info("No data available yet. Start billing to see analytics!")
        return

    df['date'] = pd.to_datetime(df['date'])
    today = datetime.now().date()
    
    # Stats
    today_revenue = df[df['date'].dt.date == today]['total_amount'].sum()
    today_customers = df[df['date'].dt.date == today].shape[0]
    monthly_revenue = df[df['date'].dt.month == today.month]['total_amount'].sum()
    total_overall = df['total_amount'].sum()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="premium-card"><h5>Today Revenue</h5><h3>₹{today_revenue}</h3></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="premium-card"><h5>Today Customers</h5><h3>{today_customers}</h3></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="premium-card"><h5>Monthly Revenue</h5><h3>₹{monthly_revenue}</h3></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="premium-card"><h5>Total Revenue</h5><h3>₹{total_overall}</h3></div>', unsafe_allow_html=True)

    # Charts
    st.markdown("---")
    c1, c2 = st.columns(2)
    
    with c1:
        fig_cat = px.bar(df.groupby('game_type')['total_amount'].sum().reset_index(), 
                         x='game_type', y='total_amount', title="Revenue by Game Type",
                         template="plotly_dark", color_discrete_sequence=['white'])
        st.plotly_chart(fig_cat, width='stretch')
        
    with c2:
        fig_pie = px.pie(df, values='total_amount', names='game_type', title="Category Distribution",
                         template="plotly_dark", color_discrete_sequence=px.colors.sequential.Greys)
        st.plotly_chart(fig_pie, width='stretch')

    fig_line = px.line(df.groupby(df['date'].dt.date)['total_amount'].sum().reset_index(),
                       x='date', y='total_amount', title="Revenue Over Time",
                       template="plotly_dark", color_discrete_sequence=['white'])
    st.plotly_chart(fig_line, width='stretch')

def page_new_billing():
    st.title("💸 New Billing")
    
    # Simple centered layout
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<div class="premium-form-card">', unsafe_allow_html=True)
        name = st.text_input("Customer Name", placeholder="Enter Name", key=f"name_{st.session_state.bill_form_id}")
        phone = st.text_input("Phone Number", placeholder="Enter Phone (Optional)", key=f"phone_{st.session_state.bill_form_id}")
        
        c1, c2 = st.columns(2)
        with c1:
            game_type = st.selectbox("Game Type", list(settings['pricing'].keys()), key=f"game_{st.session_state.bill_form_id}")
        with c2:
            hours = st.number_input("Hours", min_value=0.5, step=0.5, value=1.0, key=f"hours_{st.session_state.bill_form_id}")
            
        rate = float(settings['pricing'].get(game_type, 0))
        total = hours * rate
        
        st.markdown(f"<h2 style='text-align:center;'>Total: ₹{total}</h2>", unsafe_allow_html=True)
        
        if st.button("CONFIRM BILL", use_container_width=True):
            if not name:
                st.error("Please enter Customer Name")
            else:
                bill_data = {
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "customer_name": name,
                    "phone": phone if phone else "N/A",
                    "game_type": game_type,
                    "hours": hours,
                    "rate": rate,
                    "total_amount": total
                }
                save_bill_to_db(bill_data)
                st.session_state.last_bill = bill_data
                st.success("Bill Saved!")
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

        if 'last_bill' in st.session_state:
            st.markdown("---")
            bill = st.session_state.last_bill
            pdf_bytes = generate_pdf(bill)
            
            # Create two columns for buttons
            col_b1, col_b2 = st.columns(2)
            
            with col_b1:
                st.download_button(
                    label="💾 DOWNLOAD BILL",
                    data=pdf_bytes,
                    file_name=f"Invoice_{bill['customer_name']}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            
            with col_b2:
                # Use a custom component to handle printing via Blob URL (bypassing data URI security blocks)
                b64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')
                
                # We embed the style inside the component because it's in an iframe
                component_html = f"""
                    <style>
                    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap');
                    .print-btn {{
                        background-color: white;
                        color: black;
                        border: none;
                        padding: 10px 24px;
                        font-weight: bold;
                        border-radius: 4px;
                        transition: all 0.2s ease-in-out;
                        width: 100%;
                        cursor: pointer;
                        font-family: 'Inter', sans-serif;
                        font-size: 14px;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        text-transform: uppercase;
                        letter-spacing: 1px;
                        height: 44px;
                        box-sizing: border-box;
                    }}
                    .print-btn:hover {{
                        transform: scale(1.02);
                        box-shadow: 0 0 15px rgba(255, 255, 255, 0.4);
                    }}
                    body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; }}
                    </style>
                    <button class="print-btn" onclick="printPDF()">🖨️ PRINT BILL</button>
                    <script>
                    function printPDF() {{
                        const b64 = "{b64_pdf}";
                        const byteCharacters = atob(b64);
                        const byteNumbers = new Array(byteCharacters.length);
                        for (let i = 0; i < byteCharacters.length; i++) {{
                            byteNumbers[i] = byteCharacters.charCodeAt(i);
                        }}
                        const byteArray = new Uint8Array(byteNumbers);
                        const file = new Blob([byteArray], {{type: 'application/pdf'}});
                        const fileURL = URL.createObjectURL(file);
                        
                        // Open in new window and print
                        const printWindow = window.open(fileURL);
                        // Some browsers need a slight delay to load the PDF
                    }}
                    </script>
                """
                components.html(component_html, height=50)
            
            if st.button("Start New Bill", use_container_width=True):
                # Clear last bill and increment form ID to erase details
                st.session_state.pop('last_bill', None)
                st.session_state.bill_form_id += 1
                st.rerun()
            st.markdown("<div style='height: 100px;'></div>", unsafe_allow_html=True)

def page_customer_records():
    st.title("🗂 Customer Records")
    
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM bills ORDER BY id DESC", conn)
    conn.close()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        search = st.text_input("🔍 Search by Name", placeholder="Type name to filter...")
        if search:
            df = df[df['customer_name'].str.contains(search, case=False)]
        
        # Modern HTML Table Rendering
        if not df.empty:
            table_html = """<div class="modern-table-container"><table class="modern-table"><thead><tr><th>ID</th><th>DATE</th><th>CUSTOMER</th><th>GAME</th><th>TOTAL</th></tr></thead><tbody>"""
            for _, row in df.iterrows():
                table_html += f"""<tr><td style="color: #666; font-weight: bold;">#{row['id']}</td><td>{row['date']}</td><td style="font-weight: 600;">{row['customer_name']}</td><td><span class="game-badge">{row['game_type']}</span></td><td style="color: #ffffff; font-weight: 800;">₹{row['total_amount']}</td></tr>"""
            table_html += "</tbody></table></div>"
            st.markdown(table_html, unsafe_allow_html=True)
        else:
            st.info("No matching records found.")
    
    with col2:
        st.subheader("🗑 Record Management")
        
        # We'll use a standard container instead of the custom div to avoid stray borders
        with st.container(border=True):
            if not df.empty:
                # Single Record Delete
                options = {f"ID: {row['id']} | {row['customer_name']}": row['id'] for _, row in df.iterrows()}
                selected_option = st.selectbox("Select record", list(options.keys()))
                
                if st.button("DELETE SELECTED", use_container_width=True):
                    record_id = options[selected_option]
                    conn = sqlite3.connect(DB_NAME)
                    c = conn.cursor()
                    c.execute("DELETE FROM bills WHERE id = ?", (record_id,))
                    conn.commit()
                    conn.close()
                    st.success(f"Record {record_id} deleted!")
                    st.rerun()
                
                st.markdown("---")
                st.write("Bulk Delete Operations")
                
                # Monthly Delete
                if st.button("🔥 DELETE CURRENT MONTH", use_container_width=True):
                    curr_month = datetime.now().strftime("%Y-%m")
                    conn = sqlite3.connect(DB_NAME)
                    c = conn.cursor()
                    c.execute("DELETE FROM bills WHERE date LIKE ?", (f"{curr_month}%",))
                    conn.commit()
                    conn.close()
                    st.warning("Current month records wiped!")
                    st.rerun()
                    
                # Yearly Delete
                if st.button("💣 DELETE CURRENT YEAR", use_container_width=True):
                    curr_year = datetime.now().strftime("%Y")
                    conn = sqlite3.connect(DB_NAME)
                    c = conn.cursor()
                    c.execute("DELETE FROM bills WHERE date LIKE ?", (f"{curr_year}%",))
                    conn.commit()
                    conn.close()
                    st.error("Full year records wiped!")
                    st.rerun()
            else:
                st.info("No records to manage")

def page_revenue_report():
    st.title("📊 Revenue Reports")
    
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM bills", conn)
    conn.close()
    
    if df.empty:
        st.info("No data to report.")
        return

    df['date'] = pd.to_datetime(df['date'])
    
    # Filters
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", df['date'].min().date())
    with col2:
        end_date = st.date_input("End Date", df['date'].max().date())
        
    mask = (df['date'].dt.date >= start_date) & (df['date'].dt.date <= end_date)
    filtered_df = df.loc[mask]
    
    st.markdown(f"### Report from {start_date} to {end_date}")
    if not filtered_df.empty:
        # Modern HTML Table Rendering
        table_html = """<div class="modern-table-container"><table class="modern-table"><thead><tr><th>ID</th><th>DATE</th><th>CUSTOMER</th><th>GAME</th><th>TOTAL</th></tr></thead><tbody>"""
        for _, row in filtered_df.iterrows():
            table_html += f"""<tr><td style="color: #666; font-weight: bold;">#{row['id']}</td><td>{row['date']}</td><td style="font-weight: 600;">{row['customer_name']}</td><td><span class="game-badge">{row['game_type']}</span></td><td style="color: #ffffff; font-weight: 800;">₹{row['total_amount']}</td></tr>"""
        table_html += "</tbody></table></div>"
        st.markdown(table_html, unsafe_allow_html=True)
    else:
        st.info("No records found for this period.")
    
    # Export
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button("Export as CSV", csv, "revenue_report.csv", "text/csv")
    
    # Aggregates
    st.markdown("---")
    total = filtered_df['total_amount'].sum()
    st.metric("Total Period Revenue", f"₹{total}")
    
    cat_rev = filtered_df.groupby('game_type')['total_amount'].sum().reset_index()
    fig = px.bar(cat_rev, x='game_type', y='total_amount', color='game_type', template="plotly_dark")
    st.plotly_chart(fig, width='stretch')

def page_settings():
    st.title("⚙️ Business Settings")
    
    global settings
    
    with st.expander("Business Details", expanded=True):
        settings['business_name'] = st.text_input("Gaming Zone Name", settings['business_name'])
        settings['address'] = st.text_area("Address", settings['address'])
        settings['phone'] = st.text_input("Phone Number", settings['phone'])
        settings['email'] = st.text_input("Email", settings['email'])
        settings['gst_number'] = st.text_input("GST Number", settings['gst_number'])

    with st.expander("Default Pricing (₹ per Hour)"):
        col1, col2 = st.columns(2)
        with col1:
            settings['pricing']['PC'] = st.number_input("PC", value=settings['pricing']['PC'])
            settings['pricing']['PS5'] = st.number_input("PS5", value=settings['pricing']['PS5'])
        with col2:
            settings['pricing']['VR'] = st.number_input("VR", value=settings['pricing']['VR'])
            settings['pricing']['Racing Simulator'] = st.number_input("Racing Simulator", value=settings['pricing']['Racing Simulator'])

    if st.button("SAVE SETTINGS", use_container_width=True):
        save_settings(settings)
        st.success("✅ Settings Updated Successfully!")
        st.toast("Configuration Saved", icon="💾")
    
    st.markdown("<div style='height: 200px;'></div>", unsafe_allow_html=True)

# ==========================================
# APP MAIN LOOP
# ==========================================
def main():
    st.set_page_config(page_title="Black Arena Gaming Zone", page_icon="🎮", layout="wide")
    apply_custom_css()
    
    if not st.session_state.authenticated:
        login_page()
    else:
        # Sidebar
        st.sidebar.markdown(f"<h1 style='text-align: center;'>{settings['business_name']}</h1>", unsafe_allow_html=True)
        st.sidebar.markdown("---")
        
        page = st.sidebar.selectbox("Go to", ["Dashboard", "New Billing", "Customer Records", "Revenue Report", "Settings"])
        
        if st.sidebar.button("LOGOUT"):
            st.session_state.authenticated = False
            st.rerun()
            
        if page == "Dashboard":
            page_dashboard()
        elif page == "New Billing":
            page_new_billing()
        elif page == "Customer Records":
            page_customer_records()
        elif page == "Revenue Report":
            page_revenue_report()
        elif page == "Settings":
            page_settings()

if __name__ == "__main__":
    main()

