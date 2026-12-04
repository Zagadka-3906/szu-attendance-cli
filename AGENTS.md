# 项目约定

## 提交信息一律用中文

格式：`<类型>(<范围>): <中文说明>`

```
修复(指纹): 对齐站点的大写十六进制格式
新增(排程): 同楼栋多次签到的坐标间距约束
文档(部署): 补充 systemd 时区说明
```

- 类型用 `feat / fix / docs / refactor / test / build / chore` 均可，括号里写模块名
- **标题和正文都写中文**，不要中英混排成 "fix: xxx" 这种
- 已由 `.githooks/commit-msg` 拦截英文提交，`git commit` 前会自动校验

启用钩子（每个克隆只需一次）：

```bash
git config core.hooksPath .githooks
```

## 代码风格

- Python 3.10+，只用 `requests` / `PyYAML` / `cryptography` 三个运行期依赖
- 注释与日志用中文，变量名、函数名、接口字段保留英文原样
- 新功能必须能在无网络环境下 `python -m compileall` 通过

## 敏感文件

`creds.bin`、`state.json`、`fingerprint.txt`、`plan.json`、`config.yaml` 已在 `.gitignore` 中，
**任何情况下不要提交**。推送前自查：

```bash
git diff --cached --name-only | grep -E 'creds|state|plan|config\.yaml|fingerprint' && echo "有敏感文件！"
```
