import sys
import time
from generator import HMEGenerator
from tools import load_cookies_from_json, save_emails_to_csv

csv_filename = "emails.csv"

def init_generator():
    cookies = load_cookies_from_json("cookies.json")
    if not cookies:
        print("Błąd: Nie udało się załadować ciasteczek z cookies.json. Upewnij się, że plik istnieje i ma poprawną strukturę.")
        return None

    try:
        return HMEGenerator(cookies=cookies)
    except Exception as e:
        print(f"Błąd podczas inicjalizacji generatora: {e}")
        return None

def sync_emails_to_csv(generator: HMEGenerator):
    raw_emails = generator.get_all_emails()
    if raw_emails is None:
        print("Błąd: Nie udało się pobrać e-maili z iCloud. Sprawdź, czy ciasteczka są aktualne.")
        return False

    try:
        parsed_emails = generator.parse_emails(raw_emails)
        print(f"Pomyślnie sparsowano {len(parsed_emails)} e-maili.")
    except Exception as e:
        print(f"Błąd podczas parsowania e-maili: {e}")
        return False

    print(f"Zapisywanie/Aktualizacja pliku {csv_filename}...")
    try:
        save_emails_to_csv(parsed_emails, csv_filename)
        print(f"Pomyślnie zaktualizowano plik {csv_filename} unikalnymi e-mailami.")
        return True
    except Exception as e:
        print(f"Błąd podczas zapisu do CSV: {e}")
        return False

def handle_load_emails():
    print("\n--- Rozpoczynanie pobierania e-maili ---")
    generator = init_generator()
    if generator is None:
        return

    sync_emails_to_csv(generator)

def handle_generate_emails():
    print("\n--- Generowanie nowych e-maili ---")
    count_str = input("Podaj liczbę e-maili do wygenerowania: ").strip()
    try:
        count = int(count_str)
        if count <= 0:
            raise ValueError
    except ValueError:
        print("Błąd: Podaj poprawną dodatnią liczbę całkowitą.")
        return

    label = input("Podaj etykietę / label (Enter = 'HME Generator'): ").strip() or "HME Generator"
    note = input("Podaj notatkę (opcjonalnie, Enter = brak): ").strip()

    generator = init_generator()
    if generator is None:
        return

    created_emails = []
    for i in range(1, count + 1):
        raw_gen = generator.generate_new_email()
        if raw_gen is None or raw_gen.get("success") is False:
            error_info = raw_gen.get("error") if isinstance(raw_gen, dict) else None
            print(f"[{i}/{count}] Błąd podczas generowania e-maila: {error_info or 'Sprawdź ciasteczka lub limity iCloud.'}")
            break

        try:
            email = generator.parse_genereted_email(raw_gen)["email"]
        except Exception as e:
            print(f"[{i}/{count}] Błąd podczas parsowania wygenerowanego e-maila: {e}")
            break

        raw_res = generator.reserve_email(email, label=label, note=note)
        if raw_res is None or raw_res.get("success") is False:
            error_info = raw_res.get("error") if isinstance(raw_res, dict) else None
            print(f"[{i}/{count}] Błąd podczas rezerwacji e-maila {email}: {error_info or 'Niepowodzenie rezerwacji.'}")
            break

        created_emails.append(email)
        print(f"[{i}/{count}] Wygenerowano i zarezerwowano: {email}")

        if i < count:
            time.sleep(1)

    print(f"Zakończono: utworzono {len(created_emails)} z {count} e-maili.")

    if created_emails:
        print("Synchronizowanie listy e-maili z plikiem CSV...")
        sync_emails_to_csv(generator)

def main():
    while True:
        print("\n=== Menu HideMyEmail Generator ===")
        print("1. Pobierz wszystkie e-maile i zapisz do CSV")
        print("2. Wygeneruj i zarezerwuj nowe e-maile")
        print("0. Wyjście")
        
        choice = input("Wybierz opcję: ").strip()
        
        if choice == "1":
            handle_load_emails()
        elif choice == "2":
            handle_generate_emails()
        elif choice == "0":
            print("Zamykanie programu. Do widzenia!")
            sys.exit(0)
        else:
            print("Niepoprawny wybór. Spróbuj ponownie.")

if __name__ == "__main__":
    main()
