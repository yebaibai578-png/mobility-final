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
});
