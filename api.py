import requests

url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
response = requests.get(url, timeout=10)

if response.status_code == 200:
    data = response.json()
    print("Coin:", "bitcoin")
    print("Price (USD):", data["bitcoin"]["usd"])
else:
    print("FAILED:", response.status_code)
