const { request } = require('../../utils/request');

Page({
  data: {
    user: null,
    dailyMinutes: 120,
    loading: true,
    error: '',
  },

  onShow() {
    this.load();
  },

  load() {
    this.setData({ loading: true, error: '' });
    request('/api/auth/me')
      .then((user) => this.setData({ user, dailyMinutes: user.daily_minutes, loading: false }))
      .catch((err) => this.setData({ loading: false, error: err.message }));
  },

  onDaily(e) {
    this.setData({ dailyMinutes: Number(e.detail.value || 0) });
  },

  saveDaily() {
    const value = Number(this.data.dailyMinutes);
    if (!value || value < 30 || value > 720) {
      wx.showToast({ title: '请输入 30–720 之间的分钟数', icon: 'none' });
      return;
    }
    request('/api/auth/me', { method: 'PUT', data: { daily_minutes: value } })
      .then((user) => {
        this.setData({ user, dailyMinutes: user.daily_minutes });
        wx.showToast({ title: '已保存，重新生成计划后生效', icon: 'none' });
      })
      .catch((err) => wx.showToast({ title: err.message, icon: 'none' }));
  },

  logout() {
    wx.showModal({
      title: '退出登录',
      content: '退出后需要重新输入账号密码',
      success: (res) => {
        if (!res.confirm) return;
        wx.removeStorageSync('token');
        const app = getApp();
        if (app) app.globalData.token = '';
        wx.reLaunch({ url: '/pages/login/login' });
      },
    });
  },
});
