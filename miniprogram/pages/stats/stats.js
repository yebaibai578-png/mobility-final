const { request } = require('../../utils/request');

Page({
  data: {
    summary: null,
    forecast: null,
    rate: 0,
    loading: true,
    error: '',
  },

  onShow() {
    this.load();
  },

  load() {
    this.setData({ loading: true, error: '' });
    Promise.all([request('/api/stats/summary'), request('/api/stats/forecast')])
      .then(([summary, forecast]) => {
        const subjects = summary.subjects.map((s) => {
          const percent = s.total_minutes ? Math.round((s.done_minutes / s.total_minutes) * 100) : 0;
          return Object.assign({}, s, { percent, bar: Math.min(100, Math.max(2, percent)) });
        });
        this.setData({
          summary: Object.assign({}, summary, { subjects }),
          forecast,
          rate: Math.round((summary.completion_rate || 0) * 100),
          loading: false,
        });
      })
      .catch((err) => this.setData({ loading: false, error: err.message }));
  },

  // 把统计口算拼成一段文字，复制到剪贴板，方便发到群里（不需要后端接口）
  copyReport() {
    const { summary, forecast, rate } = this.data;
    if (!summary) return;

    const lines = [
      '考期 · 复习周报',
      `总体：已完成 ${summary.total_done_minutes} / ${summary.total_plan_minutes} 分钟（${rate}%）`,
      '各科：',
      ...summary.subjects.map(
        (s) => `- ${s.subject_name}：${s.done_minutes}/${s.total_minutes} 分钟（${s.percent}%）`
      ),
      '',
      `预测：${forecast.message}`,
      `近 7 天速度：${forecast.speed_minutes_per_day} 分钟/天`,
    ];

    wx.setClipboardData({
      data: lines.join('\n'),
      success: () => wx.showToast({ title: '周报已复制', icon: 'none' }),
    });
  },
});
