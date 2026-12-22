package com.luoyang.museum.service;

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
        msg.setText("您好：\n\n"
                + "您正在重置洛阳博物馆文物展示平台的登录密码，验证码：" + code + "\n\n"
                + "验证码 " + minutes + " 分钟内有效，请勿泄露给他人。\n"
                + "如非本人操作，请忽略本邮件。");
        mailSender.send(msg);
    }
}
