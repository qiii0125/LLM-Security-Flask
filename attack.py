import requests
import threading

# Sinkron dengan app.py versi Secured yang berjalan di port 5005
url = "http://127.0.0.1:5005/chat"
payload = {"user_input": "Jelaskan sejarah komputasi kuantum secara singkat!"}

stats = {"200": 0, "429": 0, "other": 0, "error": 0}
stats_lock = threading.Lock()


def send_request(thread_id):
    try:
        # Timeout 60 detik agar 3 request pertama yang lolos kuota sempat mendapat respon 200
        res = requests.post(url, data=payload, timeout=60)
        if res.status_code == 429:
            print(f"[Thread {thread_id:02d}] 🛡️ DIBLOKIR! Status: 429 Too Many Requests")
            with stats_lock:
                stats["429"] += 1
        elif res.status_code == 200:
            print(f"[Thread {thread_id:02d}] ⚠️ Lolos (Masuk kuota limit) - Status: 200")
            with stats_lock:
                stats["200"] += 1
        else:
            print(f"[Thread {thread_id:02d}] 🚫 Ditolak - Status: {res.status_code}")
            with stats_lock:
                stats["other"] += 1
    except Exception as e:
        print(f"[Thread {thread_id:02d}] ❌ Error: {e}")
        with stats_lock:
            stats["error"] += 1


print(f"🔥 Menguji ketahanan server di {url} (20 Threads bersamaan)...")
threads = [threading.Thread(target=send_request, args=(i,)) for i in range(1, 21)]

for t in threads:
    t.start()
for t in threads:
    t.join()

print("\n" + "=" * 55)
print("✅ Pengujian selesai! Ringkasan Hasil:")
print(f"   - Lolos kuota (HTTP 200)          : {stats['200']} request")
print(f"   - Diblokir Rate Limiter (HTTP 429): {stats['429']} request")
print(f"   - Status lainnya (400/403/500)    : {stats['other']} request")
print(f"   - Error / Timeout                 : {stats['error']} request")
print("=" * 55)