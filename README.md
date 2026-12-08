# 移动项目开发 · 期末作品

《移动项目开发》课程期末考核作品：微信小程序前端 + 自建 FastAPI 后端。
选题与功能清单见开发文档第 2 节。

## 技术栈

| 层 | 选型 |
|---|---|
| 前端 | 微信小程序原生（WXML / WXSS / JavaScript） |
| 后端 | FastAPI + SQLite |
| 鉴权 | JWT（PyJWT）+ bcrypt 密码哈希 |
| 部署 | Dockerfile / docker-compose，另备 start.bat 本地启动兜底 |

## 目录结构

```
backend/       FastAPI 服务：接口、数据模型、鉴权、业务逻辑
miniprogram/   小程序前端：页面、组件、请求封装
docs/          开发文档与过程材料（分步表、验证记录、AI 协作记录）
```

## 本地运行

```powershell
# 后端
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed.py                                   # 灌演示数据（账号 demo / 123456）
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 前端
# 微信开发者工具导入 miniprogram/ 目录
# 详情 → 本地设置 → 勾选“不校验合法域名、web-view、TLS 版本以及 HTTPS 证书”
```

接口文档：启动后访问 http://127.0.0.1:8000/docs

## 小程序页面

| 页面 | 路径 | 作用 |
|---|---|---|
| 登录 / 注册 | `pages/login` | 登录拿 JWT，存本地 |
| 今日 | `pages/today` | 今日任务、完成进度，可打卡 / 顺延 / 删除 |
| 考试 | `pages/exams` | 考试列表，倒计时，长按删除 |
| 考试详情 | `pages/exam-detail` | 编辑考试、添加科目、生成计划 |
| 统计 | `pages/stats` | 各科投入柱状图 + 考前完成轮次预测 |
| 我的 | `pages/mine` | 修改每日可用时长、退出登录 |

## 在微信开发者工具里打开

1. 导入项目，目录选 `miniprogram/`
2. AppID 选「测试号」即可（项目里已配置 touristappid）
3. 右上角「详情 → 本地设置」勾选「不校验合法域名、web-view、TLS 版本以及 HTTPS 证书」
4. 先启动后端（双击 `backend\start.bat`），再用 `demo / 123456` 登录

> 真机预览时，把 `miniprogram/app.js` 里的 `baseUrl` 改成电脑的局域网 IP（如 `http://192.168.1.5:8000`），手机和电脑要在同一个 Wi-Fi。

## 开发进度

| 日期 | 事项 | 状态 |
|---|---|---|
| 12-08 | 立项、仓库初始化 | 完成 |
| 12-08 ~ 12-12 | 后端：数据模型、鉴权、业务接口 | 进行中 |
| 12-13 ~ 12-16 | 前端：页面与联调 | 待开始 |
| 12-17 | 边界测试与缺陷修复 | 待开始 |
| 12-18 ~ 12-20 | 开发文档与答辩准备 | 待开始 |
| 12-21 | 打包提交 | 待开始 |
