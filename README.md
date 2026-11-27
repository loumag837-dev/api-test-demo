# API 自动化测试框架（Demo）

一套可直接运行的 **requests + pytest** 接口自动化测试框架，覆盖登录鉴权、增删改查、参数化数据驱动与可视化报告。

完全离线：内置 FastAPI Mock 服务，无需外网、无需被测环境即可跑通全部用例。

![测试报告](docs/report.png)

## 特性

- **分层设计**：配置 / 公共能力 / Mock 服务 / 用例 / 数据 分离
- **环境切换**：改 `config/settings.yaml` 或设置 `ENV=prod`，用例零改动
- **统一下发请求**：`HttpClient` 封装超时、日志、耗时统计、5xx 自动重试
- **登录态复用**：session 级 `auth_client` fixture，自动注入 Bearer Token
- **数据驱动**：参数化数据放 `data/user_cases.yaml`，加用例不必改代码
- **一键报告**：`pytest-html` 生成单文件 HTML，可离线发给别人看
- **标签分组**：`smoke` / `regression`，支持按需执行
- **失败可回溯**：断言失败自动打印状态码与响应体，日志写入 `logs/run.log`

## 目录结构

```
api-test-demo/
├── config/settings.yaml      # 环境配置（dev/prod、超时、重试、账号）
├── common/
│   ├── config.py             # 配置加载 + 环境变量切换
│   ├── http_client.py        # requests 封装（日志/耗时/重试/token）
│   ├── asserts.py            # 断言助手（失败带响应体）
│   └── logger.py             # 控制台 + 文件日志
├── mock_server/app.py        # 本地 Mock API（登录 + 用户 CRUD + 分页）
├── data/user_cases.yaml      # 数据驱动用例
├── testcases/test_user_api.py# 测试用例
├── conftest.py               # 全局 fixture（自动起停服务、登录态）
├── run.py                    # 一键执行
└── pytest.ini                # pytest 配置与标记
```

## 快速开始

```bash
pip install -r requirements.txt
python run.py
```

跑完后打开 `reports/report.html` 查看报告。

常用命令：

```bash
python run.py                      # 全部用例
python run.py -m smoke             # 只跑冒烟
python run.py -k crud              # 按名称筛选
```

## 用例覆盖

| 用例 | 验证点 |
|---|---|
| `test_health` | 服务健康检查 |
| `test_login_success` | 正常登录返回 token |
| `test_login_wrong_password` | 错误密码返回 401 |
| `test_request_without_token_rejected` | 无 token 访问受保护接口返回 401 |
| `test_create_user` | 数据驱动：合法数据 201，缺字段 422 |
| `test_user_crud_flow` | 创建→查询→修改→删除→确认 404 全链路 |
| `test_list_users_pagination` | 分页字段与每页条数校验 |

## 版本说明（踩坑记录）

`pytest 9.x` + `pytest-html 4.2.x` 会导致报告页面「环境」和用例表格空白——数据在页面里，但 JS 渲染失败。
本项目锁定 `pytest 8.x` + `pytest-html 4.1.x`，`requirements.txt` 中已限制版本范围。

## 如何扩展

1. **接真实环境**：把 `settings.yaml` 的 `prod.base_url` 改成被测地址，`ENV=prod python run.py`
2. **加接口**：在 `testcases/` 下新建文件，复用 `auth_client` 即可
3. **加数据**：往 `data/*.yaml` 加一条，用例会自动多跑一组
4. **接 CI**：在流水线里执行 `python -m pytest -m smoke --junitxml=result.xml`

## 简历 / 面试怎么讲

> 基于 requests + pytest 搭建接口自动化框架，分层封装 HTTP 客户端与断言，支持环境切换、Token 复用、YAML 数据驱动和 5xx 重试；用 FastAPI 自建 Mock 服务实现离线可运行；覆盖鉴权、CRUD、分页等 7 组用例，并接入 pytest-html 产出可视化报告。

可以演示的三点：**自动起停服务**、**数据驱动加一条数据就多一组用例**、**失败断言直接打印响应体**。
