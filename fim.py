import hashlib
import os
import time

script_dir = os.path.dirname(os.path.abspath(__file__))
MONITOR_FOLDER = os.path.join(script_dir, "protected_files")
BASELINE_PATH = os.path.join(script_dir, "baseline.txt")

def calculate_hash(file_path):
    """Calculates the SHA-256 hash of a single file."""
    try:
        with open(file_path, "rb") as f:
            file_bytes = f.read()
            return hashlib.sha256(file_bytes).hexdigest()
    except FileNotFoundError:
        return None

def create_baseline():
    """Scans the folder and saves all file hashes to baseline.txt"""
    os.makedirs(MONITOR_FOLDER, exist_ok=True)
    print(f"🎒 Creating baseline for folder: '{MONITOR_FOLDER}'...")
    with open(BASELINE_PATH, "w") as baseline_file:
        for filename in os.listdir(MONITOR_FOLDER):
            full_path = os.path.join(MONITOR_FOLDER, filename)
            if os.path.isfile(full_path):
                file_hash = calculate_hash(full_path)
                baseline_file.write(f"{full_path}|{file_hash}\n")
                print(f"Stored: {filename} -> {file_hash}")
    print("✅ Baseline successfully created and saved to baseline.txt!\n")

def monitor_integrity():
    """Continuously monitors the folder against the baseline.txt dictionary."""
    if not os.path.exists(MONITOR_FOLDER):
        print(f"❌ ERROR: Monitor folder '{MONITOR_FOLDER}' does not exist. Please create a baseline first.")
        return

    if not os.path.exists(BASELINE_PATH):
        print("❌ ERROR: No baseline.txt found! Please create a baseline first.")
        return

    # Load baseline into a dictionary {file_path: trusted_hash}
    baseline_dict = {}
    with open(BASELINE_PATH, "r") as f:
        for line in f:
            if "|" in line:
                parts = line.strip().split("|")
                baseline_dict[parts[0]] = parts[1]

    print("🚨 Real-Time Monitor STARTED. Watching for unauthorized changes... (Press CTRL+C to stop)")
    
    # The Infinite Monitoring Loop
    while True:
        try:
            # 1. Check files that exist in the folder right now
            current_files = []
            for filename in os.listdir(MONITOR_FOLDER):
                full_path = os.path.join(MONITOR_FOLDER, filename)
                if os.path.isfile(full_path):
                    current_files.append(full_path)
                    current_hash = calculate_hash(full_path)

                    # CASE A: The file is brand new (wasn't in our baseline)
                    if full_path not in baseline_dict:
                        print(f"⚠️  [ALERT] NEW UNBASELINED FILE CREATED: {full_path}")
                    
                    # CASE B: The file exists, but its hash changed (tampering)
                    elif current_hash != baseline_dict[full_path]:
                        print(f"🔥 [CRITICAL ALERT] FILE MODIFIED/TAMPERED: {full_path}")

            # CASE C: A file was in our baseline, but it's missing from the folder now (deletion)
            for baselined_file in list(baseline_dict.keys()):
                if baselined_file not in current_files:
                    print(f"💀 [ALERT] FILE DELETED/MISSING: {baselined_file}")
                    # Remove it from the dictionary so we don't spam alerts
                    del baseline_dict[baselined_file]

            # Sleep for 1 second to give the CPU a break before scanning again
            time.sleep(1)

        except KeyboardInterrupt:
            print("\n🛑 Monitor stopped by user. Coordinator out!")
            break

# Switchboard to let you choose what to do
if __name__ == "__main__":
    print("--- Blue Team File Integrity Monitor ---")
    print("1) Create/Reset Baseline")
    print("2) Start Real-Time Monitoring")
    choice = input("Select an option (1 or 2): ")

    if choice == "1":
        create_baseline()
    elif choice == "2":
        monitor_integrity()
    else:
        print("Invalid choice.")