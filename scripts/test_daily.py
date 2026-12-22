import json, subprocess, urllib.request
MYSQL = r"C:\Program Files\MySQL\MySQL Server 8.1\bin\mysql.exe"
def sql(q):
    subprocess.run([MYSQL, "-uroot", "-p123456", "-D", "luoyang_museum",
                    "--default-character-set=utf8mb4", "-e", q], capture_output=True)

def daily():
    r = json.loads(urllib.request.urlopen("http://localhost:8080/api/relics/daily", timeout=20).read().decode())
    return r["data"]["id"], r["data"]["name"]

d1, n1 = daily(); print("第 1 次:", d1, n1)
d2, n2 = daily(); print("第 2 次:", d2, n2)
print("两次是否一致:", d1 == d2)

other = 63 if d1 != 63 else 62
sql("UPDATE relic SET status=0 WHERE id=%d;" % other)
d3, n3 = daily(); print("下架另一件(%d)后:" % other, d3, n3, "| 是否不变:", d1 == d3)
sql("UPDATE relic SET status=1 WHERE id=%d;" % other)

sql("UPDATE relic SET status=0 WHERE id=%d;" % d1)
d4, n4 = daily(); print("下架当天那件(%d)后:" % d1, d4, n4, "| 是否自动补选:", d1 != d4)
sql("UPDATE relic SET status=1 WHERE id=%d;" % d1)

out = subprocess.run([MYSQL, "-uroot", "-p123456", "-D", "luoyang_museum", "-N", "-B",
                      "--default-character-set=utf8mb4", "-e",
                      "SELECT stat_date, relic_id FROM daily_relic;"],
                     capture_output=True, encoding="utf-8").stdout
print("daily_relic 表:", out.strip())