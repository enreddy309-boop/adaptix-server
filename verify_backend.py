import requests

BASE_URL = "http://127.0.0.1:8000"

def test_endpoints():
    print("--- Starting ADAPTIX Backend Verification ---")
    session = requests.Session()

    # 1. Root / Health
    r = session.get(f"{BASE_URL}/")
    assert r.status_code == 200, f"Health check failed: {r.status_code} {r.text}"
    print("✓ Health Check Passed:", r.json())

    # 2. Login
    login_payload = {"username": "admin", "password": "adaptix123"}
    r = session.post(f"{BASE_URL}/auth/login", json=login_payload)
    assert r.status_code == 200, f"Login failed: {r.status_code} {r.text}"
    print("✓ Auth POST /auth/login Passed")

    # 3. GET /auth/me
    r = session.get(f"{BASE_URL}/auth/me")
    assert r.status_code == 200, f"GET /auth/me failed: {r.status_code}"
    print("✓ Auth GET /auth/me Passed")

    # 4. Production & Throughput
    for ep in ["/production?range=today", "/production?range=yesterday", "/throughput?range=today"]:
        r = session.get(f"{BASE_URL}{ep}")
        assert r.status_code == 200, f"GET {ep} failed: {r.status_code}"
        print(f"✓ Production GET {ep} Passed (count: {len(r.json())})")

    # 5. Maintenance APIs + New Actions
    maint_endpoints = [
        "/maintenance/dashboard",
        "/maintenance/machines",
        "/maintenance/parameters",
        "/maintenance/machine/WD001",
        "/maintenance/trend?machineId=WD001&parameter=temperature",
        "/maintenance/upcoming",
        "/maintenance/history",
        "/maintenance/actions/alerts",
        "/maintenance/actions/recommendations"
    ]
    for ep in maint_endpoints:
        r = session.get(f"{BASE_URL}{ep}")
        assert r.status_code == 200, f"GET {ep} failed: {r.status_code}"
        print(f"✓ Maintenance GET {ep} Passed")

    # 6. Accumulation APIs + New Actions
    acc_endpoints = [
        "/accumulation/overview",
        "/accumulation/queue-trend",
        "/accumulation/risk-ranking",
        "/accumulation/line-status",
        "/accumulation/alerts",
        "/accumulation/recommendations",
        "/accumulation/root-cause",
        "/accumulation/hotspots",
        "/accumulation/insight",
        "/accumulation/actions/alerts",
        "/accumulation/actions/recommendations"
    ]
    for ep in acc_endpoints:
        r = session.get(f"{BASE_URL}{ep}")
        assert r.status_code == 200, f"GET {ep} failed: {r.status_code}"
        print(f"✓ Accumulation GET {ep} Passed")

    print("\n🎉 ALL ADAPTIX BACKEND ENDPOINTS PASSED VERIFICATION! 🎉")

if __name__ == "__main__":
    test_endpoints()