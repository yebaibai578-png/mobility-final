const { request } = require('../../utils/request');
const { tomorrowStr } = require('../../utils/date');

const STATUS_TEXT = { todo: '未开始', part: '进行中', done: '已完成' };

Page({
  data: {
    tasks: [],
    total: 0,
    done: 0,
    percent: 0,
    loading: true,
    error: '',
  },

  // 用 onShow 而不是 onLoad：从别的页面返回时也要刷新
  onShow() {
    this.load();
  },

  load() {
    this.setData({ loading: true, error: '' });
    request('/api/plan/today')
      .then((list) => {
        const tasks = list.map((t) =>
          Object.assign({}, t, {
            status_text: STATUS_TEXT[t.status] || t.status,
            actual_text: t.actual_minutes != null ? ` · 实际 ${t.actual_minutes} 分钟` : '',
          })
        );
        const total = tasks.reduce((sum, t) => sum + t.minutes, 0);
        const done = tasks.reduce((sum, t) => sum + this.doneMinutes(t), 0);
        this.setData({
          tasks,
          total,
          done,
          percent: total ? Math.round((done / total) * 100) : 0,
          loading: false,
        });
      })
      .catch((err) => this.setData({ loading: false, error: err.message }));
  },

  // 部分完成按一半时间算，和 backend/services/scheduler.py 保持一致；
  // 有实际时长就按实际算，没填才退回计划时长
  doneMinutes(task) {
    const base = task.actual_minutes != null ? task.actual_minutes : task.minutes;
    if (task.status === 'done') return base;
    if (task.status === 'part') return Math.round(base / 2);
    return 0;
  },

  onTapTask(e) {
    const task = this.data.tasks[e.currentTarget.dataset.index];
    wx.showActionSheet({
      itemList: ['标记完成', '标记部分完成', '标记未开始', '顺延到明天', '删除任务'],
      success: (res) => {
        if (res.tapIndex === 0) {
          this.finish(task, 'done');
          return;
        }
        if (res.tapIndex === 1) {
          this.finish(task, 'part');
          return;
        }
        if (res.tapIndex === 3) {
          this.patch(task.id, { plan_date: tomorrowStr() }, '已顺延到明天');
          return;
        }
        if (res.tapIndex === 4) {
          this.remove(task);
          return;
        }
        this.patch(task.id, { status: 'todo' }, '已改回未开始');
      },
    });
  },

  // 打卡时问一句"实际做了多久"，默认填计划时长，直接确认就等于按计划完成
  finish(task, status) {
    wx.showModal({
      title: status === 'done' ? '这次实际做了多少分钟？' : '这次做了多少分钟？',
      editable: true,
      content: String(task.minutes),
      placeholderText: `默认 ${task.minutes} 分钟`,
      success: (res) => {
        if (!res.confirm) return;
        const raw = (res.content || '').trim();
        const minutes = raw === '' ? task.minutes : Number(raw);
        if (!Number.isInteger(minutes) || minutes <= 0 || minutes > 1440) {
          wx.showToast({ title: '请输入 1–1440 之间的整数', icon: 'none' });
          return;
        }
        this.patch(task.id, { status, actual_minutes: minutes }, '已记录');
      },
    });
  },

  patch(id, body, tip) {
    wx.showLoading({ title: '保存中', mask: true });
    request(`/api/plan/tasks/${id}`, { method: 'PATCH', data: body })
      .then(() => {
        wx.hideLoading();
        wx.showToast({ title: tip, icon: 'none' });
        this.load();
      })
      .catch((err) => {
        wx.hideLoading();
        wx.showToast({ title: err.message, icon: 'none' });
      });
  },

  remove(task) {
    wx.showModal({
      title: '删除任务',
      content: `确定删除「${task.subject_name}」的这条任务？`,
      success: (res) => {
        if (!res.confirm) return;
        request(`/api/plan/tasks/${task.id}`, { method: 'DELETE' })
          .then(() => this.load())
          .catch((err) => wx.showToast({ title: err.message, icon: 'none' }));
      },
    });
  },

  generate() {
    wx.showLoading({ title: '排程中', mask: true });
    request('/api/plan/generate', { method: 'POST' })
      .then((res) => {
        wx.hideLoading();
        if (!res.created) {
          wx.showToast({ title: '先去「考试」建考试和科目', icon: 'none' });
          return;
        }
        wx.showToast({ title: `已排 ${res.created} 个任务`, icon: 'none' });
        this.load();
      })
      .catch((err) => {
        wx.hideLoading();
        wx.showToast({ title: err.message, icon: 'none' });
      });
  },
});
