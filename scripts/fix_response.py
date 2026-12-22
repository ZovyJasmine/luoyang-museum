p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
s = s.replace("from flask import Flask, jsonify, request", "from flask import Flask, Response, jsonify, request", 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("已导入 Response")