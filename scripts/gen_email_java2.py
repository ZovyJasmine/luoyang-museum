B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"

# SysUser 加 email
p = B + r"\entity\SysUser.java"
s = open(p, encoding="utf-8").read()
if "private String email" not in s:
    s = s.replace("    private String nickname;", "    private String nickname;\n\n    private String email;", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("SysUser 已加 email")

# UserRegisterDTO 加 email
p = B + r"\dto\UserRegisterDTO.java"
s = open(p, encoding="utf-8").read()
if "private String email" not in s:
    s = s.replace("import jakarta.validation.constraints.NotBlank;",
                  "import jakarta.validation.constraints.Email;\nimport jakarta.validation.constraints.NotBlank;", 1)
    s = s.replace("""    @Size(max = 20, message = "昵称不能超过 20 字")
    private String nickname;""", """    @Size(max = 20, message = "昵称不能超过 20 字")
    private String nickname;

    @Email(message = "邮箱格式不正确")
    @Size(max = 100, message = "邮箱过长")
    private String email;""", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("UserRegisterDTO 已加 email")

# UserAuthService 加方法
p = B + r"\service\UserAuthService.java"
s = open(p, encoding="utf-8").read()
if "sendResetCode" not in s:
    s = s.replace("    UserVO profile(Long userId);", """    UserVO profile(Long userId);

    /** 发送重置验证码，返回脱敏后的邮箱，如 216****090@qq.com */
    String sendResetCode(String username);

    /** 用验证码重置密码 */
    void resetPassword(String username, String code, String newPassword);""", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("UserAuthService 已加方法")