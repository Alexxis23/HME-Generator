import os
import csv
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def parse_date(date_val):
    """
    Parses a date value which can be a timestamp (int, float, or digit string)
    or a formatted date string into a datetime object.
    """
    if isinstance(date_val, (int, float)):
        # If timestamp is in milliseconds (typical for iCloud, e.g. 13 digits)
        if date_val > 1e11:
            return datetime.fromtimestamp(date_val / 1000.0)
        return datetime.fromtimestamp(date_val)
    elif isinstance(date_val, str):
        if date_val.isdigit():
            val = float(date_val)
            if val > 1e11:
                return datetime.fromtimestamp(val / 1000.0)
            return datetime.fromtimestamp(val)
        # Try parsing formatted date strings
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
            try:
                return datetime.strptime(date_val, fmt)
            except ValueError:
                continue
    # Default fallback to epoch if parsing fails
    return datetime.fromtimestamp(0)

def save_emails_to_csv(emails: list, filepath: str = "emails.csv"):
    """
    Saves a list of emails to a CSV file. Updates the file if it exists,
    ensures all email addresses (hme) are unique, sorts them by creation date,
    and converts timestamps to readable date strings.
    """
    if not os.path.isabs(filepath):
        filepath = os.path.join(BASE_DIR, filepath)
        
    existing_emails = {}
    
    # 1. Read existing CSV if it exists
    if os.path.exists(filepath):
        try:
            with open(filepath, mode="r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    hme = row.get("hme")
                    if hme:
                        existing_emails[hme] = {
                            "hme": hme,
                            "forwarding_to": row.get("forwarding_to", ""),
                            "label": row.get("label", ""),
                            "note": row.get("note", ""),
                            "date": row.get("date", ""),
                            "active": row.get("active", "")
                        }
        except Exception as e:
            print(f"Error reading existing CSV: {e}")
            
    # 2. Merge new emails, overwriting/updating existing ones with the same 'hme'
    for email in emails:
        hme = email.get("hme")
        if hme:
            existing_emails[hme] = email

    # 3. Sort emails by date
    def get_sort_key(item):
        return parse_date(item.get("date"))

    sorted_emails = sorted(existing_emails.values(), key=get_sort_key)

    # 4. Convert all dates to human-readable format
    for email in sorted_emails:
        dt = parse_date(email.get("date"))
        email["date"] = dt.strftime("%Y-%m-%d %H:%M:%S")

    # 5. Write back to CSV
    fieldnames = ["hme", "forwarding_to", "label", "note", "date", "active"]
    try:
        with open(filepath, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for email in sorted_emails:
                row = {field: email.get(field, "") for field in fieldnames}
                writer.writerow(row)
    except Exception as e:
        print(f"Error writing to CSV: {e}")

def load_cookies_from_json(filepath: str = "cookies.json") -> str:
    """
    Loads cookies from a JSON file and formats them as a string
    compatible with HMEGenerator (Cookie header format: name1=value1; name2=value2).
    """
    if not os.path.isabs(filepath):
        filepath = os.path.join(BASE_DIR, filepath)
        
    if not os.path.exists(filepath):
        print(f"Cookies file not found: {filepath}")
        return ""
        
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            cookies_list = json.load(f)
        
        cookie_pairs = []
        for cookie in cookies_list:
            name = cookie.get("name")
            value = cookie.get("value")
            if name and value is not None:
                cookie_pairs.append(f"{name}={value}")
        
        return "; ".join(cookie_pairs)
    except Exception as e:
        print(f"Error loading cookies from JSON: {e}")
        return ""
