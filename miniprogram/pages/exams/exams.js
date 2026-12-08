const { request } = require('../../utils/request');
const { daysUntil } = require('../../utils/date');

Page({
  data: {
    exams: [],
    loading: true,
    error: '',
  },

  onShow() {
    this.load();
  },

  load() {
    this.setData({ loading: true, error: '' });
    request('/api/exams')
      .then((list) => {
        const exams = list.map((e) => {
          const left = daysUntil(e.exam_date);
          return Object.assign({}, e, {
            days_left: left,
            urgent: left >= 0 && left <= 7,
            label: left < 0 ? '已结束' : left === 0 ? '就是今天' : `还有 ${left} 天`,
          });
        });
        this.setData({ exams, loading: false });
      })
      .catch((err) => this.setData({ loading: false, error: err.message }));
  },

  create() {
    wx.navigateTo({ url: '/pages/exam-detail/exam-detail?id=0' });
  },

  open(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/exam-detail/exam-detail?id=${id}` });
  },

  remove(e) {
    const { id, name } = e.currentTarget.dataset;
    wx.showModal({
      title: '删除考试',
      content: `确定删除「${name}」？它下面的科目和任务会一起删掉`,
      confirmColor: '#e05b1f',
      success: (res) => {
        if (!res.confirm) return;
        request(`/api/exams/${id}`, { method: 'DELETE' })
          .then(() => {
            wx.showToast({ title: '已删除', icon: 'none' });
            this.load();
          })
          .catch((err) => wx.showToast({ title: err.message, icon: 'none' }));
      },
    });
  },
});
