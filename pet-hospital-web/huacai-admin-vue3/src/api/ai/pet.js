import request from '@/utils/request'

// 宠物品种识别（单个图片）
export function identifyPet(image, userId) {
  const formData = new FormData()
  formData.append('image', image)
  if (userId) {
    formData.append('userId', userId)
  }
  return request({
    url: '/ai/pet/identify',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 宠物品种识别（批量图片）
export function identifyPetsBatch(images, userId) {
  const formData = new FormData()
  images.forEach((image, index) => {
    formData.append('images', image)
  })
  if (userId) {
    formData.append('userId', userId)
  }
  return request({
    url: '/ai/pet/identify/batch',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 宠物识别服务健康检查
export function checkPetServiceHealth() {
  return request({
    url: '/ai/pet/health',
    method: 'get'
  })
}

// 宠物识别服务信息
export function getPetServiceInfo() {
  return request({
    url: '/ai/pet/info',
    method: 'get'
  })
}