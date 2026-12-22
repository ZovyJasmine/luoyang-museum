p = r"D:\毕业设计\ai-service\app.py"
s = open(p, encoding="utf-8").read()
old = ("        if best >= 0.8 and best_seg and best_seg != name:" + chr(10) +
       "            results.append({'name': name, 'score': round(best, 2)," + chr(10) +
       "                            'corrected': text.replace(best_seg, name, 1)})")
new = ("        # 2 字词太容易误匹配（如「饰出」→「石虎」），要求拼音完全一致" + chr(10) +
       "        threshold = 1.0 if n <= 2 else 0.8" + chr(10) +
       "        if best >= threshold and best_seg and best_seg != name:" + chr(10) +
       "            results.append({'name': name, 'score': round(best, 2)," + chr(10) +
       "                            'corrected': text.replace(best_seg, name, 1)})")
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("2 字词阈值已收紧")