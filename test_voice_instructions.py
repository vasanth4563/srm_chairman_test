import requests
import json
import os
BASE_URL = "http://localhost:8000"
MANAGER_USER = "bob_jones"
EMPLOYEE_USER = "alice_brown"

print(f"Logging in as Manager {MANAGER_USER}...")
mgr_login_response = requests.post(f"{BASE_URL}/login", json={"username": MANAGER_USER, "password": "VTdyxqaAB9tIuLRS"})
mgr_token = mgr_login_response.json()["access_token"]

print("\nCreating a dummy audio file for instruction...")
dummy_file_path = "dummy_instruction.m4a"
with open(dummy_file_path, "wb") as f:
    f.write(b"dummy instruction content")

print(f"\nManager uploading voice instruction to {EMPLOYEE_USER}...")
with open(dummy_file_path, "rb") as f:
    upload_response = requests.post(
        f"{BASE_URL}/instructions/voice", 
        headers={"Authorization": f"Bearer {mgr_token}"}, 
        data={"recipient_username": EMPLOYEE_USER},
        files={"file": ("instruction.m4a", f, "audio/m4a")}
    )

print("Upload Response:", upload_response.status_code, upload_response.text)

print(f"\nLogging in as Employee {EMPLOYEE_USER}...")
emp_login_response = requests.post(f"{BASE_URL}/login", json={"username": EMPLOYEE_USER, "password": "MR4tUb8twpvqDpR_"})
emp_token = emp_login_response.json()["access_token"]

print("\nEmployee fetching voice instructions...")
get_response = requests.get(f"{BASE_URL}/instructions/voice", headers={"Authorization": f"Bearer {emp_token}"})
print("Get Response:", get_response.status_code)
print(json.dumps(get_response.json(), indent=2))

print("\nCleaning up dummy file...")
os.remove(dummy_file_path)
print("Test complete!")
