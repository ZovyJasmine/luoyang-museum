p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\UserController.java"
s = open(p, encoding="utf-8").read()

if "/forgot/send-code" in s:
    print("已存在")
else:
    s = s.replace("import com.luoyang.museum.dto.UserLoginDTO;",
                  "import com.luoyang.museum.dto.ResetPasswordDTO;\nimport com.luoyang.museum.dto.UserLoginDTO;", 1)
    methods = '''
    @Operation(summary = "发送重置密码验证码")
    @PostMapping("/forgot/send-code")
    public Result<Map<String, String>> sendResetCode(@RequestBody Map<String, String> body) {
        String username = body.getOrDefault("username", "").trim();
        if (username.isEmpty()) {
            throw new com.luoyang.museum.common.BizException(400, "请输入用户名");
        }
        String masked = userAuthService.sendResetCode(username);
        return Result.ok(Map.of("email", masked));
    }

    @Operation(summary = "用验证码重置密码")
    @PostMapping("/forgot/reset")
    public Result<Void> resetPassword(@Valid @RequestBody ResetPasswordDTO dto) {
        userAuthService.resetPassword(dto.getUsername().trim(), dto.getCode(), dto.getNewPassword());
        return Result.ok();
    }

'''
    marker = "    @Operation(summary = \"当前用户信息\")"
    assert marker in s
    s = s.replace(marker, methods + marker, 1)

    if "import java.util.Map;" not in s:
        s = s.replace("import org.springframework.web.bind.annotation.RestController;",
                      "import org.springframework.web.bind.annotation.RestController;\n\nimport java.util.Map;", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("Controller 已加重置接口")