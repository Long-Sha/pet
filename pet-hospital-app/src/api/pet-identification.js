import request from '@/utils/request'

/**
 * 宠物识别API模块
 */

/**
 * 识别宠物品种
 * @param {File} image - 图片文件
 * @param {Object} options - 可选参数
 * @returns {Promise} 识别结果
 */
export function identifyPet(image, options = {}) {
  const formData = new FormData()
  formData.append('image', image)

  if (options.userId) {
    formData.append('userId', options.userId)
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

/**
 * 批量识别宠物品种
 * @param {Array<File>} images - 图片文件数组
 * @returns {Promise} 识别结果数组
 */
export function identifyPetsBatch(images) {
  const formData = new FormData()
  images.forEach((image, index) => {
    formData.append(`images`, image)
  })

  return request({
    url: '/ai/pet/identify/batch',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 检查宠物识别服务状态
 * @returns {Promise} 服务状态
 */
export function checkPetServiceHealth() {
  return request({
    url: '/ai/pet/health',
    method: 'get'
  })
}

/**
 * 获取宠物识别服务信息
 * @returns {Promise} 服务信息
 */
export function getPetServiceInfo() {
  return request({
    url: '/ai/pet/info',
    method: 'get'
  })
}

/**
 * 保存识别记录
 * @param {Object} recordData - 记录数据
 * @returns {Promise} 保存结果
 */
export function saveIdentificationRecord(recordData) {
  return request({
    url: '/ai/pet/record/save',
    method: 'post',
    data: recordData
  })
}

/**
 * 获取用户识别记录列表
 * @param {Object} params - 查询参数
 * @returns {Promise} 记录列表
 */
export function getIdentificationRecords(params = {}) {
  return request({
    url: '/ai/pet/records',
    method: 'get',
    params: params
  })
}

/**
 * 获取识别记录详情
 * @param {String} recordId - 记录ID
 * @returns {Promise} 记录详情
 */
export function getIdentificationRecordDetail(recordId) {
  return request({
    url: `/ai/pet/record/${recordId}`,
    method: 'get'
  })
}

/**
 * 删除识别记录
 * @param {String} recordId - 记录ID
 * @returns {Promise} 删除结果
 */
export function deleteIdentificationRecord(recordId) {
  return request({
    url: `/ai/pet/record/${recordId}`,
    method: 'delete'
  })
}

/**
 * 获取热门宠物品种
 * @returns {Promise} 热门品种列表
 */
export function getPopularBreeds() {
  return request({
    url: '/ai/pet/breeds/popular',
    method: 'get'
  })
}

/**
 * 获取品种详细信息
 * @param {String} breedId - 品种ID
 * @returns {Promise} 品种详情
 */
export function getBreedDetail(breedId) {
  return request({
    url: `/ai/pet/breed/${breedId}`,
    method: 'get'
  })
}