<p align="center">
  <a href="README.md">English</a> | 
  <a href="README_CN.md">简体中文</a> | 
  <a href="README_TW.md">繁體中文</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python版本">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="授權條款">
  <img src="https://img.shields.io/badge/status-stable-brightgreen.svg" alt="狀態">
</p>

# 📊 LogPulse - 輕量級終端日誌智慧分析引擎

**LogPulse** 是一個強大、零依賴的 CLI 工具，用於智慧日誌分析、模式檢測和異常告警。專為需要快速從日誌檔案中獲取洞察的開發者和系統管理員打造。

## 🎉 專案介紹

LogPulse 解決了日誌分析的常見痛點：
- **日誌量過大** - 快速識別關鍵資訊
- **模式檢測** - 自動發現錯誤、警告和異常
- **多格式支援** - 支援 Apache、Nginx、Syslog、JSON 和自訂格式
- **零依賴** - 純 Python 3.8+ 實現，無需安裝外部套件

### 🌟 自研亮點
- **智慧模式檢測**：10+ 內建模式檢測常見問題（逾時、記憶體、認證失敗）
- **異常檢測**：自動檢測錯誤峰值、突發模式和重複錯誤
- **多格式報告**：產生文字、JSON 或精美 HTML 報告
- **即時追蹤**：跟隨日誌檔案，錯誤和警告語法高亮顯示

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **多格式解析** | Apache、Nginx、Syslog、JSON、應用程式日誌 |
| 🎯 **模式檢測** | 錯誤、警告、逾時、記憶體問題、認證失敗 |
| ⚠️ **異常檢測** | 錯誤峰值、突發模式、重複錯誤 |
| 📊 **豐富報告** | 文字、JSON、HTML 輸出格式 |
| 🔄 **即時追蹤** | 跟隨模式，語法高亮顯示 |
| 📈 **統計分析** | 日誌級別分佈、時間分析、來源排行 |
| 🛠️ **零依賴** | 純 Python 3.8+，無需 pip 安裝 |

## 🚀 快速開始

### 環境要求
- Python 3.8 或更高版本
- 無需外部依賴！

### 安裝方式

```bash
# 複製儲存庫
git clone https://github.com/gitstq/logpulse.git
cd logpulse

# 或直接下載
curl -O https://raw.githubusercontent.com/gitstq/logpulse/main/logpulse.py

# 新增執行權限（選用）
chmod +x logpulse.py
```

### 基本用法

```bash
# 分析日誌檔案
python logpulse.py analyze /var/log/app.log

# 產生 HTML 報告
python logpulse.py analyze /var/log/nginx.log --format nginx --output report.html --format-output html

# 按日誌級別過濾
python logpulse.py analyze /var/log/syslog --level ERROR

# 追蹤日誌檔案並高亮顯示
python logpulse.py tail /var/log/app.log --follow --highlight

# 顯示統計資訊
python logpulse.py stats /var/log/app.log
```

## 📖 詳細使用指南

### 分析命令

```bash
# 基本分析
python logpulse.py analyze <日誌檔案>

# 帶選項分析
python logpulse.py analyze <日誌檔案> \
  --format <apache|nginx|syslog|json|application> \
  --output <輸出檔案> \
  --format-output <text|json|html> \
  --level <ERROR|WARNING|INFO|DEBUG> \
  --pattern <搜尋模式> \
  --max-lines <行數>
```

### 追蹤命令

```bash
# 顯示最後20行
python logpulse.py tail <日誌檔案> --lines 20

# 跟隨並高亮顯示
python logpulse.py tail <日誌檔案> --follow --highlight
```

### 統計命令

```bash
# 快速統計
python logpulse.py stats <日誌檔案>

# JSON 輸出
python logpulse.py stats <日誌檔案> --json
```

### 支援的日誌格式

| 格式 | 範例 |
|------|------|
| **應用程式** | `2024-05-05 10:30:45 ERROR [main] 連線失敗` |
| **Apache** | `192.168.1.1 - - [05/May/2024:10:30:45 +0000] "GET /api HTTP/1.1" 500 1234` |
| **Nginx** | `192.168.1.1 - user [05/May/2024:10:30:45 +0000] "GET /api HTTP/1.1" 200 1234 "-" "Mozilla"` |
| **Syslog** | `May  5 10:30:45 myhost myapp[1234]: 錯誤訊息` |
| **JSON** | `{"timestamp": "2024-05-05T10:30:45", "level": "ERROR", "message": "失敗"}` |

### 內建模式檢測

| 模式 | 描述 | 嚴重級別 |
|------|------|----------|
| `error` | 錯誤訊息 | 錯誤 |
| `warning` | 警告訊息 | 警告 |
| `timeout` | 逾時問題 | 錯誤 |
| `memory` | 記憶體問題 | 嚴重 |
| `disk` | 磁碟空間問題 | 嚴重 |
| `auth` | 認證失敗 | 警告 |
| `http_5xx` | HTTP 5xx 錯誤 | 錯誤 |
| `http_4xx` | HTTP 4xx 錯誤 | 警告 |
| `stack_trace` | 堆疊追蹤 | 錯誤 |
| `slow_query` | 慢查詢 | 警告 |

## 💡 設計理念

### 為什麼選擇零依賴？
LogPulse 設計為在任何環境中工作，無需依賴管理的煩惱。這使得它：
- **易於部署** - 只需複製腳本
- **安全可靠** - 無供應鏈漏洞
- **快速啟動** - 無需安裝套件
- **穩定相容** - 無版本衝突

### 架構設計
```
LogPulse
├── LogParser      - 多格式日誌解析
├── PatternDetector - 內建和自訂模式檢測
├── AnomalyDetector - 統計異常檢測
├── LogPulseEngine  - 主分析引擎
└── ReportGenerator - 多格式報告產生
```

### 後續規劃
- [ ] 即時告警與 Webhook 支援
- [ ] 基於機器學習的異常檢測
- [ ] 即時更新儀表板
- [ ] 分散式日誌聚合
- [ ] 自訂外掛系統

## 📦 部署指南

### 作為獨立腳本
```bash
# 直接執行
python logpulse.py analyze /var/log/app.log
```

### 作為 Python 模組
```python
from logpulse import LogPulseEngine

engine = LogPulseEngine()
result = engine.analyze_file('/var/log/app.log')

print(f"總行數: {result.total_lines}")
print(f"錯誤數: {result.log_levels.get('ERROR', 0)}")
```

### 系統級安裝
```bash
# 透過 pip 安裝（從原始碼）
pip install -e .

# 現在可以作為命令使用
logpulse analyze /var/log/app.log
```

## 🤝 貢獻指南

歡迎貢獻！開始步驟：

1. Fork 本儲存庫
2. 建立功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: 新增功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 提出 Pull Request

### 開發環境設定
```bash
# 複製你的 fork
git clone https://github.com/YOUR_USERNAME/logpulse.git
cd logpulse

# 執行測試
python test_logpulse.py
```

## 📄 授權條款

本專案採用 MIT 授權條款 - 詳情請查看 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  由 LogPulse 團隊用 ❤️ 打造
</p>
