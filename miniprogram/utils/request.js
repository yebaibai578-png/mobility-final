/**
 * 请求封装：统一加 baseUrl、token，统一处理 401 和网络错误。
 * 页面里只需要 `request('/api/xxx').then(...)`，不用每页重复写 wx.request。
 */

function request(path, options = {}) {
  const app = getApp();
  const baseUrl = (app && app.globalData && app.globalData.baseUrl) || 'http://127.0.0.1:8000';
  const token = wx.getStorageSync('token');

  return new Promise((resolve, reject) => {
    wx.request({
      url: baseUrl + path,
      method: options.method || 'GET',
      data: options.data || {},
      timeout: 8000,
      header: Object.assign(
        { 'Content-Type': 'application/json' },
        token ? { Authorization: 'Bearer ' + token } : {}
      ),
      success(res) {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data);
          return;
        }
        // 401 = 登录过期，清掉 token 回登录页
        if (res.statusCode === 401) {
          wx.removeStorageSync('token');
          wx.reLaunch({ url: '/pages/login/login' });
          reject(new Error('登录已过期'));
          return;
        }
        let detail = (res.data && res.data.detail) || '请求失败 ' + res.statusCode;
        if (Array.isArray(detail)) {
          // FastAPI 参数校验错误是数组，取第一条给人看
          detail = detail[0] && detail[0].msg ? detail[0].msg : '参数不合法';
        }
        reject(new Error(detail));
      },
      fail() {
        // 没网、后端没启动都会走这里
        reject(new Error('网络异常，请确认后端已启动'));
      },
    });
  });
}

module.exports = { request };
