package com.huacai.system.configure.web.service;

import com.huacai.system.general.core.redis.RedisCache;
import jakarta.mail.MessagingException;
import jakarta.mail.internet.MimeMessage;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.stereotype.Component;

import java.util.Random;
import java.util.concurrent.TimeUnit;

@Component
public class EmailService {

    private static final String EMAIL_CODE_KEY = "email_code:";
    private static final String EMAIL_RATE_KEY = "email_rate:";
    private static final int CODE_EXPIRE_MINUTES = 5;
    private static final int RATE_LIMIT_SECONDS = 60;

    @Autowired
    private JavaMailSender mailSender;

    @Autowired
    private RedisCache redisCache;

    @Value("${spring.mail.username}")
    private String from;

    public String generateCode() {
        return String.format("%06d", new Random().nextInt(1000000));
    }

    public void sendVerifyCode(String toEmail) {
        String rateKey = EMAIL_RATE_KEY + toEmail;
        if (redisCache.getCacheObject(rateKey) != null) {
            throw new RuntimeException("发送过于频繁，请60秒后再试");
        }

        String code = generateCode();
        String key = EMAIL_CODE_KEY + toEmail;
        redisCache.setCacheObject(key, code, CODE_EXPIRE_MINUTES, TimeUnit.MINUTES);
        redisCache.setCacheObject(rateKey, "1", RATE_LIMIT_SECONDS, TimeUnit.SECONDS);

        sendHtmlMail(toEmail, "丫丫宠物医院 - 邮箱验证码", buildEmailContent(code));
    }

    public void sendResetCode(String toEmail) {
        String rateKey = EMAIL_RATE_KEY + toEmail;
        if (redisCache.getCacheObject(rateKey) != null) {
            throw new RuntimeException("发送过于频繁，请60秒后再试");
        }

        String code = generateCode();
        String key = EMAIL_CODE_KEY + toEmail;
        redisCache.setCacheObject(key, code, CODE_EXPIRE_MINUTES, TimeUnit.MINUTES);
        redisCache.setCacheObject(rateKey, "1", RATE_LIMIT_SECONDS, TimeUnit.SECONDS);

        sendHtmlMail(toEmail, "丫丫宠物医院 - 密码重置验证码", buildResetContent(code));
    }

    public boolean verifyCode(String email, String code) {
        String key = EMAIL_CODE_KEY + email;
        String storedCode = redisCache.getCacheObject(key);
        return storedCode != null && storedCode.equals(code);
    }

    public void removeCode(String email) {
        redisCache.deleteObject(EMAIL_CODE_KEY + email);
    }

    private void sendHtmlMail(String to, String subject, String html) {
        try {
            MimeMessage message = mailSender.createMimeMessage();
            MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");
            helper.setFrom(from);
            helper.setTo(to);
            helper.setSubject(subject);
            helper.setText(html, true);
            mailSender.send(message);
        } catch (MessagingException e) {
            throw new RuntimeException("邮件发送失败: " + e.getMessage(), e);
        }
    }

    private String buildEmailContent(String code) {
        return "<div style='max-width:600px;margin:0 auto;padding:20px;font-family:Arial,sans-serif'>"
                + "<h2 style='color:#4CAF50'>丫丫宠物医院</h2>"
                + "<p>您的邮箱验证码是：</p>"
                + "<div style='background:#f5f5f5;padding:20px;text-align:center;margin:20px 0'>"
                + "<span style='font-size:32px;font-weight:bold;letter-spacing:8px;color:#333'>" + code + "</span>"
                + "</div>"
                + "<p style='color:#999;font-size:12px'>验证码" + CODE_EXPIRE_MINUTES + "分钟内有效，请勿泄露给他人。</p>"
                + "</div>";
    }

    private String buildResetContent(String code) {
        return "<div style='max-width:600px;margin:0 auto;padding:20px;font-family:Arial,sans-serif'>"
                + "<h2 style='color:#FF9800'>丫丫宠物医院</h2>"
                + "<p>您正在重置密码，验证码是：</p>"
                + "<div style='background:#f5f5f5;padding:20px;text-align:center;margin:20px 0'>"
                + "<span style='font-size:32px;font-weight:bold;letter-spacing:8px;color:#333'>" + code + "</span>"
                + "</div>"
                + "<p style='color:#999;font-size:12px'>验证码" + CODE_EXPIRE_MINUTES + "分钟内有效，如非本人操作请忽略。</p>"
                + "</div>";
    }
}
