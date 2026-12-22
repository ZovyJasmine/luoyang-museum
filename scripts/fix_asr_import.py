p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AsrController.java"
s = open(p, encoding="utf-8").read()
if "import lombok.RequiredArgsConstructor;" not in s:
    s = s.replace("import io.swagger.v3.oas.annotations.tags.Tag;",
                  "import io.swagger.v3.oas.annotations.tags.Tag;" + chr(10) + "import lombok.RequiredArgsConstructor;", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("import added")