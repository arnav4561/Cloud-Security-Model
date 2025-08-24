# simulation_baseline.py (Final Dynamic Version)

import requests
import time
import argparse

BASE_URL = "http://127.0.0.1:5000"
session = requests.Session()

def register_user(username, password, role):
    """Programmatically registers a user."""
    print(f"--- Registering test user: '{username}' with role: '{role}' ---")
    requests.post(f"{BASE_URL}/register", data={'username': username, 'password': password, 'role': role})

def login_as(username, password):
    """Logs in as the specified user."""
    print(f"\n--- Logging in as '{username}' ---")
    response = session.post(f"{BASE_URL}/login", data={'username': username, 'password': password})
    if "Welcome" in response.text:
        print("✅ Login successful.")
        return True
    print("❌ Login FAILED.")
    return False

def make_request(filename):
    """Makes a request using the currently logged-in session."""
    response = session.get(f"{BASE_URL}/download/{filename}")
    print(f"Request for '{filename}', Status Code: {response.status_code}")

def main(username, password, role):
    """Runs the simulation for the baseline system for a specified user and role."""
    print(f"--- Running BASELINE Simulation for user: {username} (Role: {role}) ---")
    
    input("IMPORTANT: Ensure app_baseline.py is running and you have uploaded 'doctor_report.txt' and 'admin_manual.pdf'. Press Enter...")

    # Register the user with the specified role
    register_user(username, password, role)

    # Log in as the user
    if not login_as(username, password):
        return

    print("\n--- Performing test actions for baseline ---")
    make_request('doctor_report.txt')
    time.sleep(0.5)
    make_request('admin_manual.pdf')
    
    print("\n--- Baseline Simulation Complete ---")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a baseline simulation for a specific user.")
    parser.add_argument("--username", required=True, help="The username of the user to test.")
    parser.add_argument("--password", required=True, help="The password for the user.")
    parser.add_argument("--role", required=True, help="The role to register the user with (e.g., 'guest', 'doctor').")
    
    args = parser.parse_args()
    main(args.username, args.password, args.role)