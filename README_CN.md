<p align="center">
  <a href="README.md">English</a> | 
  <a href="README_CN.md">简体中文</a> | 
  <a href="README_TW.md">繁體中文</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python版本">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="许可证">
  <img src="https://img.shields.io/badge/status-stable-brightgreen.svg" alt="状态">
</p>

# 📊 LogPulse - 轻量级终端日志智能分析引擎

**LogPulse** 是一个强大、零依赖的CLI工具，用于智能日志分析、模式检测和异常告警。专为需要快速从日志文件中获取洞察的开发者和系统管理员打造。

## 🎉 项目介绍

LogPulse 解决了日志分析的常见痛点：
- **日志量过大** - 快速识别关键信息
- **模式检测** - 自动发现错误、警告和异常
- **多格式支持** - 支持 Apache、Nginx、Syslog、JSON 和自定义格式
- **零依赖** - 纯 Python 3.8+ 实现，无需安装外部包

### 🌟 自研亮点
- **智能模式检测**：10+ 内置模式检测常见问题（超时、内存、认证失败）
- **异常检测**：自动检测错误峰值、突发模式和重复错误
- **多格式报告**：生成文本、JSON 或精美 HTML 报告
- **实时追踪**：跟随日志文件，错误和警告语法高亮显示

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **多格式解析** | Apache、Nginx、Syslog、JSON、应用程序日志 |
| 🎯 **模式检测** | 错误、警告、超时、内存问题、认证失败 |
| ⚠️ **异常检测** | 错误峰值、突发模式、重复错误 |
| 📊 **丰富报告** | 文本、JSON、HTML 输出格式 |
| 🔄 **实时追踪** | 跟随模式，语法高亮显示 |
| 📈 **统计分析** | 日志级别分布、时间分析、来源排行 |
| 🛠️ **零依赖** | 纯 Python 3.8+，无需 pip 安装 |

## 🚀 快速开始

### 环境要求
- Python 3.8 或更高版本
- 无需外部依赖！

### 安装方式

```bash
# 克隆仓库
git clone https://github.com/gitstq/logpulse.git
cd logpulse

# 或直接下载
curl -O https://raw.githubusercontent.com/gitstq/logpulse/main/logpulse.py

# 添加执行权限（可选）
chmod +x logpulse.py
```

### 基本用法

```bash
# 分析日志文件
python logpulse.py analyze /var/log/app.log

# 生成 HTML 报告
python logpulse.py analyze /var/log/nginx.log --format nginx --output report.html --format-output html

# 按日志级别过滤
python logpulse.py analyze /var/log/syslog --level ERROR

# 追踪日志文件并高亮显示
python logpulse.py tail /var/log/app.log --follow --highlight

# 显示统计信息
python logpulse.py stats /var/log/app.log
```

## 📖 详细使用指南

### 分析命令

```bash
# 基本分析
python logpulse.py analyze <日志文件>

# 带选项分析
python logpulse.py analyze <日志文件> \
  --format <apache|nginx|syslog|json|application> \
  --output <输出文件> \
  --format-output <text|json|html> \
  --level <ERROR|WARNING|INFO|DEBUG> \
  --pattern <搜索模式> \
  --max-lines <行数>
```

### 追踪命令

```bash
# 显示最后20行
python logpulse.py tail <日志文件> --lines 20

# 跟随并高亮显示
python logpulse.py tail <日志文件> --follow --highlight
```

### 统计命令

```bash
# 快速统计
python logpulse.py stats <日志文件>

# JSON 输出
python logpulse.py stats <日志文件> --json
```

### 支持的日志格式

| 格式 | 示例 |
|------|------|
| **应用程序** | `2024-05-05 10:30:45 ERROR [main] 连接失败` |
| **Apache** | `192.168.1.1 - - [05/May/2024:10:30:45 +0000] "GET /api HTTP/1.1" 500 1234` |
| **Nginx** | `192.168.1.1 - user [05/May/2024:10:30:45 +0000] "GET /api HTTP/1.1" 200 1234 "-" "Mozilla"` |
| **Syslog** | `May  5 10:30:45 myhost myapp[1234]: 错误消息` |
| **JSON** | `{"timestamp": "2024-05-05T10:30:45", "level": "ERROR", "message": "失败"}` |

### 内置模式检测

| 模式 | 描述 | 严重级别 |
|------|------|----------|
| `error` | 错误消息 | 错误 |
| `warning` | 警告消息 | 警告 |
| `timeout` | 超时问题 | 错误 |
| `memory` | 内存问题 | 严重 |
| `disk` | 磁盘空间问题 | 严重 |
| `auth` | 认证失败 | 警告 |
| `http_5xx` | HTTP 5xx 错误 | 错误 |
| `http_4xx` | HTTP 4xx 错误 | 警告 |
| `stack_trace` | 堆栈跟踪 | 错误 |
| `slow_query` | 慢查询 | 警告 |

## 💡 设计理念

### 为什么选择零依赖？
LogPulse 设计为在任何环境中工作，无需依赖管理的烦恼。这使得它：
- **易于部署** - 只需复制脚本
- **安全可靠** - 无供应链漏洞
- **快速启动** - 无需安装包
- **稳定兼容** - 无版本冲突

### 架构设计
```
LogPulse
├── LogParser      - 多格式日志解析
├── PatternDetector - 内置和自定义模式检测
├── AnomalyDetector - 统计异常检测
├── LogPulseEngine  - 主分析引擎
└── ReportGenerator - 多格式报告生成
```

### 后续规划
- [ ] 实时告警与 Webhook 支持
- [ ] 基于机器学习的异常检测
- [ ] 实时更新仪表盘
- [ ] 分布式日志聚合
- [ ] 自定义插件系统

## 📦 部署指南

### 作为独立脚本
```bash
# 直接运行
python logpulse.py analyze /var/log/app.log
```

### 作为 Python 模块
```python
from logpulse import LogPulseEngine

engine = LogPulseEngine()
result = engine.analyze_file('/var/log/app.log')

print(f"总行数: {result.total_lines}")
print(f"错误数: {result.log_levels.get('ERROR', 0)}")
```

### 系统级安装
```bash
# 通过 pip 安装（从源码）
pip install -e .

# 现在可以作为命令使用
logpulse analyze /var/log/app.log
```

## 🤝 贡献指南

欢迎贡献！开始步骤：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: 添加新功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 提交 Pull Request

### 开发环境设置
```bash
# 克隆你的 fork
git clone https://github.com/YOUR_USERNAME/logpulse.git
cd logpulse

# 运行测试
python test_logpulse.py
```

## 📄 许可证

本项目采用 MIT 许可证 - 详情请查看 [LICENSE](LICENSE) 文件。

---

<p align="center">
  由 LogPulse 团队用 ❤️ 打造
</p>
