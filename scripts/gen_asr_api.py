p = r"D:\毕业设计\frontend\src\api\index.js"
s = open(p, encoding="utf-8").read()
if "asrRecognize" not in s:
    s += chr(10) + """export const asrRecognize = (file) => {
  const fd = new FormData()
  fd.append('file', file)
  return http.post('/asr', fd, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 120000
  })
}
export const nameSuggest = (text) => http.get('/relics/name-suggest', { params: { text } })
"""
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("api 已加语音接口")