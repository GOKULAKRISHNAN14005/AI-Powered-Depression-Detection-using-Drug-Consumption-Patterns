import requests

try:
    res = requests.post("http://127.0.0.1:8000/chat", json={"messages": [{"role": "user", "content": "hi"}]})
    print(res.status_code, res.text[:200])
except Exception as e:
    print("Error:", e)
