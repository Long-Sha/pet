import request from '@/utils/request'

// 登录方法
export function login(username, password, code, uuid) {
  const data = {
    username,
    password,
    code,
    uuid
  }
  return request({
    'url': '/login',
    headers: {
      isToken: false
    },
    'method': 'post',
    'data': data
  })
}

// 注册方法
export function register(data) {
  return request({
    url: '/register',
    headers: {
      isToken: false
    },
    method: 'post',
    data: data
  })
}

// 获取用户详细信息
export function getInfo() {
  return request({
    'url': '/getInfo',
    'method': 'get'
  })
}

// 退出方法
export function logout() {
  return request({
    'url': '/logout',
    'method': 'post'
  })
}

// 获取验证码
export function getCodeImg() {
  return request({
    'url': '/captchaImage',
    headers: {
      isToken: false
    },
    method: 'get',
    timeout: 20000
  })
}

// 发送邮箱验证码（注册）
export function sendVerifyCode(email) {
  return request({
    url: '/sendVerifyCode',
    headers: {
      isToken: false
    },
    method: 'post',
    data: { email },
    timeout: 60000
  })
}

// 发送邮箱验证码（重置密码）
export function sendResetCode(username, email) {
  return request({
    url: '/sendResetCode',
    headers: {
      isToken: false
    },
    method: 'post',
    data: { username, email }
  })
}

// 验证邮箱验证码
export function verifyCode(email, code) {
  return request({
    url: '/verifyCode',
    headers: {
      isToken: false
    },
    method: 'post',
    data: { email, code }
  })
}

// 重置密码
export function resetPassword(username, email, code, newPassword) {
  return request({
    url: '/resetPassword',
    headers: {
      isToken: false
    },
    method: 'post',
    data: { username, email, code, newPassword }
  })
}
