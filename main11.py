import json
import os
import sqlite3
from datetime import datetime
from tabulate import tabulate

HEADERS = [
    "ID",
    "ЖСН",
    "Аты-жөні",
    "Туған күні",
    "Қан тобы",
    "Диагноз",
    "Дәрігер",
    "Жаңартылған",
]

def load_config(config_path: str) -> dict:
    if not os.path.exists(config_path):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        config_path = os.path.join(base_dir, "config", "config.json")
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def write_log(log_path: str, message: str) -> None:
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_path, "a", encoding="utf-8") as log_file:
        log_file.write(f"[{timestamp}] {message}\n")

def init_database(db_path: str) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS medical_cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            iin TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL,
            birth_date TEXT NOT NULL,
            blood_type TEXT NOT NULL,
            diagnosis TEXT NOT NULL,
            doctor TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    cursor.execute("SELECT COUNT(*) FROM medical_cards")
    if cursor.fetchone()[0] == 0:
        sample_records = [
            (
                "990512300412",
                "Ахметов Данияр Серікұлы",
                "1999-05-12",
                "A(II) Rh+",
                "ЖРВИ (жеңіл түрі)",
                "Сүлейменова А.Қ.",
                "2026-11-20 10:15",
            ),
            (
                "871103401289",
                "Нұрланова Айгерім Болатқызы",
                "1987-11-03",
                "O(I) Rh+",
                "Артериялық гипертензия I дәреже",
                "Қасымов Б.Т.",
                "2026-11-24 14:40",
            ),
            (
                "010824500731",
                "Төлегенов Ернар Маратұлы",
                "2001-08-24",
                "B(III) Rh-",
                "Жоспарлы медициналық тексеру",
                "Сүлейменова А.Қ.",
                "2026-11-26 09:30",
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO medical_cards (iin, full_name, birth_date, blood_type, diagnosis, doctor, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            sample_records,
        )
        conn.commit()
    return conn

def fetch_records(conn: sqlite3.Connection) -> list:
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, iin, full_name, birth_date, blood_type, diagnosis, doctor, updated_at
        FROM medical_cards
        ORDER BY id ASC
        """
    )
    return cursor.fetchall()

def show_all_records(conn: sqlite3.Connection) -> None:
    records = fetch_records(conn)
    if not records:
        print("\nДерекқорда медициналық карталар жоқ.")
        return
    print("\nЭлектронды медициналық карталар тізімі:")
    print(tabulate(records, headers=HEADERS, tablefmt="grid"))

def prompt_non_empty(label: str) -> str:
    while True:
        value = input(label).strip()
        if value:
            return value
        print("Бұл өріс бос болмауы тиіс. Қайта енгізіңіз.")

def add_patient(conn: sqlite3.Connection, log_path: str) -> None:
    print("\n--- Жаңа медициналық карта қосу ---")
    while True:
        iin = input("ЖСН (12 цифр): ").strip()
        if len(iin) == 12 and iin.isdigit():
            break
        print("Қате: ЖСН дәл 12 цифрдан тұруы тиіс.")

    full_name = prompt_non_empty("Аты-жөні: ")
    birth_date = prompt_non_empty("Туған күні (ЖЖЖЖ-АА-КК, мысалы 2000-03-15): ")
    blood_type = prompt_non_empty("Қан тобы (мысалы A(II) Rh+): ")
    diagnosis = prompt_non_empty("Диагноз: ")
    doctor = prompt_non_empty("Емдеуші дәрігер: ")
    updated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO medical_cards
            (iin, full_name, birth_date, blood_type, diagnosis, doctor, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (iin, full_name, birth_date, blood_type, diagnosis, doctor, updated_at),
        )
        conn.commit()
        print(f"\nСәтті сақталды: {full_name} (ЖСН: {iin}).")
        write_log(log_path, f"Жаңа карта қосылды: {full_name} (ЖСН: {iin}).")
    except sqlite3.IntegrityError:
        print(f"\nҚате: ЖСН '{iin}' жүйеде бұрыннан бар.")

def search_patient(conn: sqlite3.Connection) -> None:
    query = prompt_non_empty("\nІздеу үшін ЖСН немесе аты-жөнін енгізіңіз: ")
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, iin, full_name, birth_date, blood_type, diagnosis, doctor, updated_at
        FROM medical_cards
        WHERE iin LIKE ? OR LOWER(full_name) LIKE LOWER(?)
        ORDER BY id ASC
        """,
        (f"%{query}%", f"%{query}%"),
    )
    results = cursor.fetchall()
    if not results:
        print("Сұраныс бойынша пациент табылмады.")
        return
    print("\nТабылған медициналық карталар:")
    print(tabulate(results, headers=HEADERS, tablefmt="grid"))

def update_diagnosis(conn: sqlite3.Connection, log_path: str) -> None:
    iin = prompt_non_empty("\nЖаңартылатын пациенттің ЖСН енгізіңіз: ")
    cursor = conn.cursor()
    cursor.execute("SELECT full_name FROM medical_cards WHERE iin = ?", (iin,))
    row = cursor.fetchone()
    if not row:
        print(f"ЖСН '{iin}' бойынша пациент табылмады.")
        return

    print(f"Пациент: {row[0]}")
    new_diagnosis = prompt_non_empty("Жаңа диагноз: ")
    new_doctor = prompt_non_empty("Дәрігер: ")
    updated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    cursor.execute(
        """
        UPDATE medical_cards
        SET diagnosis = ?, doctor = ?, updated_at = ?
        WHERE iin = ?
        """,
        (new_diagnosis, new_doctor, updated_at, iin),
    )
    conn.commit()
    print("Медициналық карта сәтті жаңартылды.Енді қосымшаға мүлде кірме")
    write_log(log_path, f"Карта жаңартылды (ЖСН: {iin}): {new_diagnosis}.")

def delete_patient(conn: sqlite3.Connection, log_path: str) -> None:
    iin = prompt_non_empty("\nӨшірілетін пациенттің ЖСН енгізіңіз: ")
    cursor = conn.cursor()
    cursor.execute("SELECT full_name FROM medical_cards WHERE iin = ?", (iin,))
    row = cursor.fetchone()
    if not row:
        print(f"ЖСН '{iin}' бойынша пациент табылмады.")
        return

    confirm = input(f"'{row[0]}' картасын өшіруді растайсыз ба? (иә/жоқ): ").strip().lower()
    if confirm in ("иә", "иа", "yes", "y"):
        cursor.execute("DELETE FROM medical_cards WHERE iin = ?", (iin,))
        conn.commit()
        print("Карта дерекқордан өшірілді.")
        write_log(log_path, f"Карта өшірілді: {row[0]} (ЖСН: {iin}).")
    else:
        print("Өшіру тоқтатылды.")

def print_menu() -> None:
    print("\n=== MedCard мәзірі ===")
    print("1. Барлық медициналық карталарды көру")
    print("2. Жаңа пациент картасын қосу")
    print("3. ЖСН немесе аты-жөні бойынша іздеу")
    print("4. Диагноз бен дәрігерді жаңарту")
    print("5. Пациент картасын өшіру")
    print("0. Шығу")

def main() -> None:
    config_path = os.path.join("config", "config.json")
    config = load_config(config_path)

    app_name = config.get("app_name", "MedCard")
    version = config.get("version", "1.0.0")
    clinic_name = config.get("clinic_name", "Медициналық орталық")
    welcome_msg = config.get("welcome_message", "Жүйе жұмысқа дайын!")
    db_path = config.get("db_path", "data/medcard.db")
    log_path = config.get("log_path", "logs/app.log")

    startup_line = f"{app_name} (v{version}) | {clinic_name}: {welcome_msg}"
    print(startup_line)
    write_log(log_path, startup_line)

    conn = init_database(db_path)
    show_all_records(conn)

    try:
        while True:
            print_menu()
            try:
                choice = input("Әрекетті таңдаңыз (0-5): ").strip()
            except EOFError:
                break

            if choice == "1":
                show_all_records(conn)
            elif choice == "2":
                add_patient(conn, log_path)
            elif choice == "3":
                search_patient(conn)
            elif choice == "4":
                update_diagnosis(conn, log_path)
            elif choice == "5":
                delete_patient(conn, log_path)
            elif choice == "0":
                print("Жүйеден шығу. Сау болыңыз!")
                write_log(log_path, "Пайдаланушы жүйеден шықты.")
                break
            else:
                print("Қате таңдау. 0 мен 5 аралығындағы санды енгізіңіз.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
