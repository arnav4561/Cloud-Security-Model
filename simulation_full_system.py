# simulation_full_system.py (Final Dynamic Interactive Version)

import requests
import time
import argparse

BASE_URL = "http://127.0.0.1:5000"
session = requests.Session()

# The files we will test against are still fixed for the experiment
LOW_SECURITY_FILE = "public_memo.txt"
HIGH_SECURITY_FILE = "sensitive_report.pdf"

def register_user(username, password, role):
    print(f"--- Registering test user: '{username}' with role: '{role}' ---")
    requests.post(f"{BASE_URL}/register", data={'username': username, 'password': password, 'role': role})

def login_as(username, password):
    print(f"\n--- Logging in as '{username}' ---")
    response = session.post(f"{BASE_URL}/login", data={'username': username, 'password': password})
    if "Welcome" in response.text:
        print("✅ Login successful.")
        return True
    print("❌ Login FAILED.")
    return False

def make_request(filename):
    response = session.get(f"{BASE_URL}/download/{filename}")
    if response.status_code == 200:
        print(f"✅ SUCCESS: Access to '{filename}' was GRANTED (Status: 200).")
    else:
        print(f"❌ DENIED: Access to '{filename}' was DENIED (Status: {response.status_code}).")

def check_trust_score():
    response = session.get(f"{BASE_URL}/trust_score")
    if response.status_code == 200:
        data = response.json()
        print("\n--- Current User Status ---")
        print(f"Username:    {data['username']}")
        print(f"Alpha (Good):  {data['alpha']}")
        print(f"Beta (Bad):    {data['beta']}")
        print(f"Trust Score: {data['trust_score']}")
        print("---------------------------\n")
    else:
        print("Could not retrieve trust score.")

def main(username, password, role):
    print(f"--- Starting Interactive Simulation for user: {username} ---")
    
    input(f"IMPORTANT: Ensure server is running and you have uploaded '{LOW_SECURITY_FILE}' and '{HIGH_SECURITY_FILE}'. Press Enter...")

    # Register the user specified in the command
    register_user(username, password, role)

    # Log in as the new user
    if not login_as(username, password):
        return

    # Start the interactive menu loop
    while True:
        print("\nWhat would you like to do?")
        print(f"  1. Download Low-Security File ({LOW_SECURITY_FILE})")
        print(f"  2. Download High-Security File ({HIGH_SECURITY_FILE})")
        print("  3. Check Current Trust Score")
        print("  4. Exit")
        choice = input("Enter your choice (1-4): ")

        if choice == '1':
            make_request(LOW_SECURITY_FILE)
        elif choice == '2':
            make_request(HIGH_SECURITY_FILE)
        elif choice == '3':
            check_trust_score()
        elif choice == '4':
            print("Exiting simulation.")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run an interactive tiered access simulation for a specific user.")
    parser.add_argument("--username", required=True, help="The username of the user to test.")
    parser.add_argument("--password", required=True, help="The password for the user.")
    parser.add_argument("--role", required=True, help="The role to register the user with (e.g., 'guest').")
    
    args = parser.parse_args()
    main(args.username, args.password, args.role)