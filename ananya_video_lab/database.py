import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    );

    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        primary_phone TEXT UNIQUE NOT NULL,
        alternate_phone TEXT,
        email TEXT,
        address TEXT,
        notes TEXT,
        created_at TEXT DEFAULT (datetime('now','localtime'))
    );

    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id TEXT UNIQUE NOT NULL,
        customer_id INTEGER NOT NULL,
        booking_date TEXT NOT NULL,
        total_amount REAL DEFAULT 0,
        advance_paid REAL DEFAULT 0,
        balance REAL DEFAULT 0,
        status TEXT DEFAULT 'Confirmed',
        remarks TEXT,
        created_at TEXT DEFAULT (datetime('now','localtime')),
        FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS sub_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER NOT NULL,
        event_type TEXT NOT NULL,
        event_date TEXT,
        venue TEXT,
        start_time TEXT,
        end_time TEXT,
        FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS event_types (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    );

    CREATE TABLE IF NOT EXISTS services_catalog (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        default_rate REAL DEFAULT 0,
        unit TEXT DEFAULT 'Event'
    );

    CREATE TABLE IF NOT EXISTS booking_services (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sub_event_id INTEGER NOT NULL,
        service_name TEXT NOT NULL,
        quantity REAL DEFAULT 1,
        rate REAL DEFAULT 0,
        subtotal REAL DEFAULT 0,
        is_karizma INTEGER DEFAULT 0,
        karizma_pages INTEGER,
        karizma_photos_per_page INTEGER,
        karizma_page_type TEXT,
        karizma_price_per_page REAL,
        FOREIGN KEY (sub_event_id) REFERENCES sub_events(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS booking_id_counter (
        year_month TEXT PRIMARY KEY,
        counter INTEGER DEFAULT 0
    );
    """)

    # Default settings
    defaults = [
        ("business_name", "Ananya Video Mixing Lab"),
        ("address", "Munger, Bihar"),
        ("phone", "9204679011"),
        ("email", "ananyavideolab@gmail.com"),
        ("tagline", "Professional Videography & Photography Services"),
        ("logo_path", ""),
    ]
    for key, val in defaults:
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (key, val))

    # Default event types
    event_types = ["Haldi", "Sangeet", "Wedding Day", "Reception",
                   "Pre-Wedding", "Post-Wedding", "Birthday", "Corporate", "Other"]
    for et in event_types:
        c.execute("INSERT OR IGNORE INTO event_types (name) VALUES (?)", (et,))

    # Default services
    services = [
        ("Cinematic Videography (4K)", 25000, "Event"),
        ("HD Videography", 15000, "Event"),
        ("Traditional Videography", 8000, "Event"),
        ("Candid Photography", 20000, "Event"),
        ("Traditional Photography", 8000, "Event"),
        ("Drone Videography", 12000, "Event"),
        ("Pre-Wedding Shoot", 18000, "Session"),
        ("Post-Wedding Shoot", 15000, "Session"),
        ("Karizma Album", 0, "Album"),
        ("LED Video Wall", 10000, "Day"),
        ("Lighted Photo Frame", 3500, "Piece"),
        ("Projector + Screen", 5000, "Day"),
        ("Video Editing", 5000, "Project"),
        ("Full Event Coverage", 45000, "Event"),
        ("Custom Service", 0, "Unit"),
    ]
    for s in services:
        c.execute("INSERT OR IGNORE INTO services_catalog (name, default_rate, unit) VALUES (?, ?, ?)", s)

    conn.commit()
    conn.close()

def generate_booking_id():
    now = datetime.now()
    ym = now.strftime("%Y%m")
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO booking_id_counter (year_month, counter) VALUES (?, 1) ON CONFLICT(year_month) DO UPDATE SET counter = counter + 1", (ym,))
    conn.commit()
    row = c.execute("SELECT counter FROM booking_id_counter WHERE year_month = ?", (ym,)).fetchone()
    counter = row["counter"]
    conn.close()
    return f"ANV-{ym}-{counter:03d}"

def insert_sample_data():
    conn = get_connection()
    c = conn.cursor()
    existing = c.execute("SELECT COUNT(*) as cnt FROM customers").fetchone()["cnt"]
    if existing > 0:
        conn.close()
        return

    # Customer 1
    c.execute("INSERT INTO customers (full_name, primary_phone, alternate_phone, email, address, notes) VALUES (?, ?, ?, ?, ?, ?)",
              ("Rajesh Kumar Sharma", "9876543210", "9876543211", "rajesh@gmail.com", "Gandhi Nagar, Munger", "VIP Client – handle with priority"))
    cid1 = c.lastrowid

    bid1 = "ANV-202604-001"
    c.execute("INSERT INTO bookings (booking_id, customer_id, booking_date, total_amount, advance_paid, balance, status, remarks) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
              (bid1, cid1, "2026-04-15", 85000, 40000, 45000, "Confirmed", "Full wedding package – 3 day event"))
    brow1 = c.lastrowid
    c.execute("INSERT INTO booking_id_counter (year_month, counter) VALUES ('202604', 1) ON CONFLICT(year_month) DO UPDATE SET counter = MAX(counter, 1)")

    # Sub-event 1: Haldi
    c.execute("INSERT INTO sub_events (booking_id, event_type, event_date, venue, start_time, end_time) VALUES (?, ?, ?, ?, ?, ?)",
              (brow1, "Haldi", "2026-04-13", "Sharma Residence, Gandhi Nagar", "10:00", "14:00"))
    se1 = c.lastrowid
    c.execute("INSERT INTO booking_services (sub_event_id, service_name, quantity, rate, subtotal) VALUES (?, ?, ?, ?, ?)",
              (se1, "Candid Photography", 1, 8000, 8000))
    c.execute("INSERT INTO booking_services (sub_event_id, service_name, quantity, rate, subtotal) VALUES (?, ?, ?, ?, ?)",
              (se1, "HD Videography", 1, 7000, 7000))

    # Sub-event 2: Wedding Day
    c.execute("INSERT INTO sub_events (booking_id, event_type, event_date, venue, start_time, end_time) VALUES (?, ?, ?, ?, ?, ?)",
              (brow1, "Wedding Day", "2026-04-15", "Royal Palace Banquet, Munger", "08:00", "22:00"))
    se2 = c.lastrowid
    c.execute("INSERT INTO booking_services (sub_event_id, service_name, quantity, rate, subtotal) VALUES (?, ?, ?, ?, ?)",
              (se2, "Cinematic Videography (4K)", 1, 25000, 25000))
    c.execute("INSERT INTO booking_services (sub_event_id, service_name, quantity, rate, subtotal) VALUES (?, ?, ?, ?, ?)",
              (se2, "Drone Videography", 1, 12000, 12000))
    c.execute("INSERT INTO booking_services (sub_event_id, service_name, quantity, rate, subtotal, is_karizma, karizma_pages, karizma_photos_per_page, karizma_page_type, karizma_price_per_page) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
              (se2, "Karizma Album", 1, 16000, 16000, 1, 32, 8, "Acrylic", 500))

    # Customer 2
    c.execute("INSERT INTO customers (full_name, primary_phone, alternate_phone, email, address, notes) VALUES (?, ?, ?, ?, ?, ?)",
              ("Priya Singh", "8765432109", "", "priya.singh@yahoo.com", "Station Road, Munger", "Pre-wedding shoot in Patna"))
    cid2 = c.lastrowid

    bid2 = "ANV-202604-002"
    c.execute("INSERT INTO bookings (booking_id, customer_id, booking_date, total_amount, advance_paid, balance, status, remarks) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
              (bid2, cid2, "2026-04-20", 38000, 15000, 23000, "Confirmed", "Pre-wedding + Reception coverage"))
    brow2 = c.lastrowid
    c.execute("INSERT INTO booking_id_counter (year_month, counter) VALUES ('202604', 2) ON CONFLICT(year_month) DO UPDATE SET counter = MAX(counter, 2)")

    c.execute("INSERT INTO sub_events (booking_id, event_type, event_date, venue, start_time, end_time) VALUES (?, ?, ?, ?, ?, ?)",
              (brow2, "Pre-Wedding", "2026-04-18", "Patna Ghats & Gardens", "06:00", "12:00"))
    se3 = c.lastrowid
    c.execute("INSERT INTO booking_services (sub_event_id, service_name, quantity, rate, subtotal) VALUES (?, ?, ?, ?, ?)",
              (se3, "Pre-Wedding Shoot", 1, 18000, 18000))
    c.execute("INSERT INTO booking_services (sub_event_id, service_name, quantity, rate, subtotal) VALUES (?, ?, ?, ?, ?)",
              (se3, "Drone Videography", 1, 12000, 12000))

    c.execute("INSERT INTO sub_events (booking_id, event_type, event_date, venue, start_time, end_time) VALUES (?, ?, ?, ?, ?, ?)",
              (brow2, "Reception", "2026-04-20", "Munger Club, Munger", "18:00", "23:00"))
    se4 = c.lastrowid
    c.execute("INSERT INTO booking_services (sub_event_id, service_name, quantity, rate, subtotal, is_karizma, karizma_pages, karizma_photos_per_page, karizma_page_type, karizma_price_per_page) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
              (se4, "Karizma Album", 1, 8000, 8000, 1, 20, 7, "Glossy", 400))

    # Customer 3
    c.execute("INSERT INTO customers (full_name, primary_phone, alternate_phone, email, address, notes) VALUES (?, ?, ?, ?, ?, ?)",
              ("Amit Verma", "7654321098", "7654321099", "", "Kasim Bazar, Munger", "Birthday event – outdoor"))
    cid3 = c.lastrowid

    bid3 = "ANV-202605-001"
    c.execute("INSERT INTO bookings (booking_id, customer_id, booking_date, total_amount, advance_paid, balance, status, remarks) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
              (bid3, cid3, "2026-05-10", 22000, 22000, 0, "Completed", "Birthday party – full coverage done"))
    brow3 = c.lastrowid
    c.execute("INSERT INTO booking_id_counter (year_month, counter) VALUES ('202605', 1) ON CONFLICT(year_month) DO UPDATE SET counter = MAX(counter, 1)")

    c.execute("INSERT INTO sub_events (booking_id, event_type, event_date, venue, start_time, end_time) VALUES (?, ?, ?, ?, ?, ?)",
              (brow3, "Birthday", "2026-05-10", "Verma Farm House, Munger", "17:00", "22:00"))
    se5 = c.lastrowid
    c.execute("INSERT INTO booking_services (sub_event_id, service_name, quantity, rate, subtotal) VALUES (?, ?, ?, ?, ?)",
              (se5, "Candid Photography", 1, 12000, 12000))
    c.execute("INSERT INTO booking_services (sub_event_id, service_name, quantity, rate, subtotal) VALUES (?, ?, ?, ?, ?)",
              (se5, "LED Video Wall", 1, 10000, 10000))

    conn.commit()
    conn.close()
