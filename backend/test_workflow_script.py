import requests
import json
import time

API_URL = "http://localhost:8001/api/v1"

def run_test():
    print("1. Creating Project...")
    res = requests.post(f"{API_URL}/projects/", json={"name": "Test Garden", "description": "Indoor Garden"})
    if res.status_code != 201:
        print(f"Failed to create project: {res.text}")
        return
    project = res.json()
    project_id = project["id"]
    print(f"Project Created: {project_id}")

    print("\n2. Fetching Steps...")
    res = requests.get(f"{API_URL}/projects/{project_id}/steps")
    steps = res.json()
    print(f"Found {len(steps)} steps.")
    
    idea_step = next(s for s in steps if s["step_type"] == "idea_input")
    decomp_step = next(s for s in steps if s["step_type"] == "decomposition")
    morph_step = next(s for s in steps if s["step_type"] == "morphology")
    risk_step = next(s for s in steps if s["step_type"] == "risk_analysis")
    
    print(f"Checking Initial Idea Data: {idea_step.get('data')}")
    if idea_step.get("data", {}).get("description") != "Indoor Garden":
        print("FAIL: Initial idea not persisted in step data!")
        return
    else:
        print("PASS: Initial idea persisted.")

    print(f"\n3. Triggering Idea Input ({idea_step['id']})...")
    res = requests.post(f"{API_URL}/workflow/{idea_step['id']}/trigger", json={"description": "A smart indoor garden with automated watering and LED lights."})
    if res.status_code != 200:
        print(f"Failed to trigger idea input: {res.text}")
        return
    print("Idea Input Completed.")
    
    print(f"\n4. Triggering Decomposition ({decomp_step['id']})...")
    # This might take time if using LLM
    start = time.time()
    res = requests.post(f"{API_URL}/workflow/{decomp_step['id']}/trigger", json={})
    if res.status_code != 200:
        print(f"Failed to trigger decomposition: {res.text}")
        return
    decomp_result = res.json()
    print(f"Decomposition Completed in {time.time() - start:.2f}s")
    print(json.dumps(decomp_result.get("data"), indent=2))
    
    if decomp_result["status"] == "failed":
        print("Decomposition failed!")
        return

    print(f"\n5. Triggering Morphology ({morph_step['id']})...")
    res = requests.post(f"{API_URL}/workflow/{morph_step['id']}/trigger", json={})
    if res.status_code != 200:
        print(f"Failed to trigger morphology: {res.text}")
        return
    morph_result = res.json()
    print("Morphology Completed.")
    data = morph_result.get("data", {})
    print(json.dumps(data, indent=2))
    
    if "errors" in data or "compliance_errors" in data:
        print("FAIL: Morphology step returned errors.")
    else:
        print("PASS: Morphology step successful.")

    print(f"\n6. Triggering Risk Analysis ({risk_step['id']})...")
    res = requests.post(f"{API_URL}/workflow/{risk_step['id']}/trigger", json={})
    if res.status_code != 200:
        print(f"Failed to trigger risk analysis: {res.text}")
        return
    risk_result = res.json()
    print("Risk Analysis Completed.")
    data = risk_result.get("data", {})
    # print(json.dumps(data, indent=2))
    
    if "risks" in data:
        print(f"PASS: Found {len(data['risks'])} risks.")
    elif isinstance(data, list) and len(data) > 0 and "category" in data[0]:
         print(f"PASS: Found {len(data)} risks (direct list).")
    elif "errors" in data or "compliance_errors" in data:
        print("FAIL: Risk step returned errors.")
    else:
        print(f"FAIL: Risk step data invalid: {data.keys()}")

if __name__ == "__main__":
    run_test()
