p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\vo\AdminUserVO.java"
s = open(p, encoding="utf-8").read()
if "JsonFormat" not in s:
    s = s.replace("import io.swagger.v3.oas.annotations.media.Schema;",
                  "import com.fasterxml.jackson.annotation.JsonFormat;" + chr(10) + "import io.swagger.v3.oas.annotations.media.Schema;", 1)
    s = s.replace("    private LocalDateTime createTime;",
                  "    @JsonFormat(pattern = \"yyyy-MM-dd HH:mm:ss\")" + chr(10) + "    private LocalDateTime createTime;", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("createTime 已加格式注解")