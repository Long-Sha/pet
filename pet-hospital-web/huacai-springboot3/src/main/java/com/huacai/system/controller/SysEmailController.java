package com.huacai.system.controller;

import com.huacai.system.configure.web.service.EmailService;
import com.huacai.system.domain.SysUser;
import com.huacai.system.general.core.domain.AjaxResult;
import com.huacai.system.general.core.domain.model.LoginBody;
import com.huacai.system.general.utils.SecurityUtils;
import com.huacai.system.service.ISysUserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
public class SysEmailController {

    @Autowired
    private EmailService emailService;

    @Autowired
    private ISysUserService userService;

    /**
     * 发送注册验证码
     */
    @PostMapping("/sendVerifyCode")
    public AjaxResult sendVerifyCode(@RequestBody Map<String, String> body) {
        String email = body.get("email");
        if (email == null || email.isEmpty()) {
            return AjaxResult.error("邮箱不能为空");
        }
        if (!email.matches("^[\\w.\\-]+@[\\w\\-]+(\\.[\\w\\-]+)+$")) {
            return AjaxResult.error("邮箱格式不正确");
        }
        try {
            emailService.sendVerifyCode(email);
            return AjaxResult.success("验证码已发送");
        } catch (RuntimeException e) {
            return AjaxResult.error(e.getMessage());
        }
    }

    /**
     * 发送密码重置验证码
     */
    @PostMapping("/sendResetCode")
    public AjaxResult sendResetCode(@RequestBody Map<String, String> body) {
        String username = body.get("username");
        String email = body.get("email");
        if (username == null || username.isEmpty()) {
            return AjaxResult.error("账号不能为空");
        }
        if (email == null || email.isEmpty()) {
            return AjaxResult.error("邮箱不能为空");
        }
        // 检查账号和邮箱是否匹配
        SysUser user = userService.selectUserByUserName(username);
        if (user == null || !email.equals(user.getEmail())) {
            return AjaxResult.error("账号与邮箱不匹配");
        }
        try {
            emailService.sendResetCode(email);
            return AjaxResult.success("验证码已发送");
        } catch (RuntimeException e) {
            return AjaxResult.error(e.getMessage());
        }
    }

    /**
     * 验证邮箱验证码
     */
    @PostMapping("/verifyCode")
    public AjaxResult verifyCode(@RequestBody Map<String, String> body) {
        String email = body.get("email");
        String code = body.get("code");
        if (email == null || code == null) {
            return AjaxResult.error("参数不完整");
        }
        if (emailService.verifyCode(email, code)) {
            return AjaxResult.success("验证成功");
        }
        return AjaxResult.error("验证码错误或已过期");
    }

    /**
     * 重置密码
     */
    @PostMapping("/resetPassword")
    public AjaxResult resetPassword(@RequestBody Map<String, String> body) {
        String username = body.get("username");
        String email = body.get("email");
        String code = body.get("code");
        String newPassword = body.get("newPassword");
        if (username == null || email == null || code == null || newPassword == null) {
            return AjaxResult.error("参数不完整");
        }
        if (newPassword.length() < 5 || newPassword.length() > 20) {
            return AjaxResult.error("密码长度必须在5到20个字符之间");
        }
        // 校验验证码
        if (!emailService.verifyCode(email, code)) {
            return AjaxResult.error("验证码错误或已过期");
        }
        // 校验账号和邮箱是否匹配
        SysUser user = userService.selectUserByUserName(username);
        if (user == null || !email.equals(user.getEmail())) {
            return AjaxResult.error("账号与邮箱不匹配");
        }
        // 重置密码
        user.setPassword(SecurityUtils.encryptPassword(newPassword));
        userService.updateUser(user);
        emailService.removeCode(email);
        return AjaxResult.success("密码重置成功");
    }
}
