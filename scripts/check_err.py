import urllib.request, urllib.error
try:
    urllib.request.urlopen('http://127.0.0.1:5173/src/views/HomeView.vue', timeout=15)
except urllib.error.HTTPError as e:
    print(e.read().decode('utf-8', 'ignore')[:1500])