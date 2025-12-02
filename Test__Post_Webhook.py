import requests

url = "http://127.0.0.1:5000/webhook"
data = {"message": "Hello from Python"}
response = requests.post(url, json=data)

print("Response:", response.text)
