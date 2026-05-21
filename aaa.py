import requests

url = "http://127.0.0.1:8000/api/v1/farms/"

farm_data = {
    "name": "Trang Trại Gà Minh Phát",
    "location": "Củ Chi, TP Hồ Chí Minh",
    "total_chicken": 15000,
    "manager_name": "Trần Văn Minh",
    "description": "Trang trại gà công nghệ cao, hệ thống tự động."
}

response = requests.post(url, json=farm_data)

print("STATUS:", response.status_code)
print("DATA:", response.json())