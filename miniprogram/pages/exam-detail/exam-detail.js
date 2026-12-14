const { request } = require('../../utils/request');
const { todayStr, daysUntil } = require('../../utils/date');

Page({
  data: {
    id: 0,
    isEdit: false, // false = 新增，true = 编辑/查看
    form: { name: '', exam_date: '', note: '' },
    subjects: [],
    subjectForm: { name: '', weight: 3, total_minutes: 600 },
    weightList: ['1（次要）', '2', '3（一般）', '4', '5（最重要）'],
    weightIndex: 2,
    loading: false,
    expired: false, // 考试日期已过：不再提供"生成计划"
    error: '',
  },

  onLoad(options) {
    const id = Number(options.id || 0);
    if (id > 0) {
      this.setData({ id, isEdit: true });
      wx.setNavigationBarTitle({ title: '考试详情' });
      this.loadExam();
      this.loadSubjects();
    } else {
      this.setData({ form: { name: '', exam_date: todayStr(), note: '' } });
      wx.setNavigationBarTitle({ title: '新增考试' });
    }
  },

  loadExam() {
    this.setData({ loading: true, error: '' });
    request(`/api/exams/${this.data.id}`)
      .then((exam) => {
        this.setData({
          form: { name: exam.name, exam_date: exam.exam_date, note: exam.note || '' },
          expired: daysUntil(exam.exam_date) < 0,
          loading: false,
        });
      })
      .catch((err) => this.setData({ loading: false, error: err.message }));
  },

  loadSubjects() {
    request(`/api/exams/${this.data.id}/subjects`)
      .then((subjects) => this.setData({ subjects }))
      .catch((err) => wx.showToast({ title: err.message, icon: 'none' }));
  },

  onName(e) {
    this.setData({ 'form.name': e.detail.value, error: '' });
  },

  onNote(e) {
    this.setData({ 'form.note': e.detail.value });
  },

  onDate(e) {
    this.setData({ 'form.exam_date': e.detail.value });
  },

  save() {
    const name = (this.data.form.name || '').trim();
    if (!name) {
      this.setData({ error: '考试名称不能为空' });
      return;
    }
    if (!this.data.form.exam_date) {
      this.setData({ error: '请选择考试日期' });
      return;
    }

    const payload = {
      name,
      exam_date: this.data.form.exam_date,
      note: (this.data.form.note || '').trim(),
    };

    if (this.data.isEdit) {
      request(`/api/exams/${this.data.id}`, { method: 'PUT', data: payload })
        .then(() => {
          this.setData({ expired: daysUntil(payload.exam_date) < 0 });
          wx.showToast({ title: '已保存', icon: 'none' });
        })
        .catch((err) => this.setData({ error: err.message }));
      return;
    }

    request('/api/exams', { method: 'POST', data: payload })
      .then((exam) => {
        // 建完直接留在详情页，方便接着加科目
        this.setData({ id: exam.id, isEdit: true });
        wx.setNavigationBarTitle({ title: '考试详情' });
        wx.showToast({ title: '已创建', icon: 'none' });
        this.loadSubjects();
      })
      .catch((err) => this.setData({ error: err.message }));
  },

  // ---------- 科目 ----------
  onSubjectName(e) {
    this.setData({ 'subjectForm.name': e.detail.value });
  },

  onSubjectMinutes(e) {
    this.setData({ 'subjectForm.total_minutes': Number(e.detail.value || 0) });
  },

  onWeightChange(e) {
    this.setData({
      weightIndex: Number(e.detail.value),
      'subjectForm.weight': Number(e.detail.value) + 1,
    });
  },

  addSubject() {
    const name = (this.data.subjectForm.name || '').trim();
    const minutes = Number(this.data.subjectForm.total_minutes);

    if (!this.data.isEdit) {
      wx.showToast({ title: '先保存考试', icon: 'none' });
      return;
    }
    if (!name) {
      wx.showToast({ title: '科目名不能为空', icon: 'none' });
      return;
    }
    if (!minutes || minutes <= 0) {
      wx.showToast({ title: '预计时长要大于 0', icon: 'none' });
      return;
    }

    request('/api/subjects', {
      method: 'POST',
      data: {
        exam_id: this.data.id,
        name,
        weight: Number(this.data.subjectForm.weight),
        total_minutes: minutes,
      },
    })
      .then(() => {
        wx.showToast({ title: '已添加', icon: 'none' });
        this.setData({ subjectForm: { name: '', weight: 3, total_minutes: 600 }, weightIndex: 2 });
        this.loadSubjects();
      })
      .catch((err) => wx.showToast({ title: err.message, icon: 'none' }));
  },

  removeSubject(e) {
    const { id, name } = e.currentTarget.dataset;
    wx.showModal({
      title: '删除科目',
      content: `确定删除「${name}」？它的任务会一起删掉`,
      confirmColor: '#e05b1f',
      success: (res) => {
        if (!res.confirm) return;
        request(`/api/subjects/${id}`, { method: 'DELETE' })
          .then(() => this.loadSubjects())
          .catch((err) => wx.showToast({ title: err.message, icon: 'none' }));
      },
    });
  },

  // ---------- 排程 ----------
  generate() {
    wx.showLoading({ title: '排程中', mask: true });
    request('/api/plan/generate', { method: 'POST' })
      .then((res) => {
        wx.hideLoading();
        wx.showToast({
          title: res.created ? `已排 ${res.created} 个任务` : '没有可排的任务',
          icon: 'none',
        });
      })
      .catch((err) => {
        wx.hideLoading();
        wx.showToast({ title: err.message, icon: 'none' });
      });
  },
});
