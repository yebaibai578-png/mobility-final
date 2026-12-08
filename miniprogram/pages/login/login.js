const { request } = require('../../utils/request');

Page({
  data: {
    username: 'demo',
    password: '123456',
    isRegister: false,
    loading: false,
    error: '',
  },

  onLoad() {
    // 已经登录过就直接进首页
    if (wx.getStorageSync('token')) {
      wx.switchTab({ url: '/pages/today/today' });
    }
  },

  onUsername(e) {
    this.setData({ username: e.detail.value, error: '' });
  },

  onPassword(e) {
    this.setData({ password: e.detail.value, error: '' });
  },

  toggleMode() {
    this.setData({ isRegister: !this.data.isRegister, error: '' });
  },

  submit() {
    if (this.data.loading) return; // 防连点

    const username = (this.data.username || '').trim();
    const password = this.data.password || '';

    // 前端校验只是体验优化，后端 Pydantic 才是最终防线
    if (!username) {
      this.setData({ error: '请输入账号' });
      return;
    }
    if (password.length < 6) {
      this.setData({ error: '密码至少 6 位' });
      return;
    }

    this.setData({ loading: true, error: '' });
    const path = this.data.isRegister ? '/api/auth/register' : '/api/auth/login';

    request(path, { method: 'POST', data: { username, password } })
      .then((res) => {
        wx.setStorageSync('token', res.access_token);
        getApp().globalData.token = res.access_token;
        wx.switchTab({ url: '/pages/today/today' });
      })
      .catch((err) => {
        this.setData({ error: err.message });
      })
      .finally(() => {
        this.setData({ loading: false });
      });
  },
});
