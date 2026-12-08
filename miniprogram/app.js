App({
  globalData: {
    // 真机调试时把这里换成电脑的局域网 IP，例如 http://192.168.1.5:8000
    baseUrl: 'http://127.0.0.1:8000',
  },

  onLaunch() {
    // 启动时把本地 token 读进内存，页面里直接用
    this.globalData.token = wx.getStorageSync('token') || '';
  },
});
