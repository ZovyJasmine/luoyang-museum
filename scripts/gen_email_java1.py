import os
B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
def w(rel, s):
    p = os.path.join(B, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("写入", rel)

w(r"entity\EmailCode.java", """package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 邮箱验证码：重置密码用，10 分钟有效、一次性。 */
@Data
@TableName("email_code")
public class EmailCode {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String username;

    private String email;

    private String code;

    private String scene;

    private LocalDateTime expireTime;

    private Integer used;

    private LocalDateTime createTime;
}
""")

w(r"mapper\EmailCodeMapper.java", """package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.EmailCode;

public interface EmailCodeMapper extends BaseMapper<EmailCode> {
}
""")

w(r"dto\ResetPasswordDTO.java", """package com.luoyang.museum.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
@Schema(description = "重置密码参数")
public class ResetPasswordDTO {

    @NotBlank(message = "用户名不能为空")
    private String username;

    @NotBlank(message = "验证码不能为空")
    private String code;

    @NotBlank(message = "新密码不能为空")
    @Size(min = 6, max = 32, message = "密码长度需在 6-32 位")
    private String newPassword;
}
""")

w(r"service\MailService.java", """package com.luoyang.museum.service;

import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.mail.SimpleMailMessage;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.stereotype.Service;

/** 发送邮件。目前只用于重置密码验证码。 */
@Service
@RequiredArgsConstructor
public class MailService {

    private final JavaMailSender mailSender;

    @Value("${spring.mail.username}")
    private String from;

    public void sendResetCode(String to, String code, int minutes) {
        SimpleMailMessage msg = new SimpleMailMessage();
        msg.setFrom(from);
        msg.setTo(to);
        msg.setSubject("【洛阳博物馆】密码重置验证码");
        msg.setText("您好：\\n\\n"
                + "您正在重置洛阳博物馆文物展示平台的登录密码，验证码：" + code + "\\n\\n"
                + "验证码 " + minutes + " 分钟内有效，请勿泄露给他人。\\n"
                + "如非本人操作，请忽略本邮件。");
        mailSender.send(msg);
    }
}
""")