# 电商商品价格自动化采集与对比工具

一款功能强大的电商价格比价工具，支持从京东、淘宝、拼多多等主流平台批量采集商品信息，自动清洗去重，智能分析性价比，支持命令行和Web网页两种使用方式。

## ✨ 功能特性

- 🛒 **多平台采集**：支持京东、淘宝、拼多多三大主流电商平台
- 🔍 **关键词搜索**：按关键词批量采集商品名称、价格、销量、评分等信息
- 🧹 **智能清洗**：自动数据标准化、去重、过滤无效数据
- 📊 **多维对比**：价格/销量/评分多维度排序，横向对比一目了然
- ⭐ **性价比推荐**：综合价格、销量、评分的智能性价比算法
- 📈 **价格趋势**：历史价格走势图表（模拟数据，可接入真实历史库）
- 💻 **CLI工具**：命令行操作，支持JSON输出，便于脚本集成
- 🌐 **Web界面**：美观的可视化网页，支持在线搜索和实时图表

## 🏗️ 项目结构

```
/workspace/
├── price_scraper/              # 核心包
│   ├── __init__.py
│   ├── models.py               # 数据模型（Product, PriceHistory, ComparisonResult）
│   ├── cleaner.py              # 数据清洗（标准化、去重、过滤）
│   ├── analyzer.py             # 数据分析（排序、统计、性价比算法）
│   ├── visualizer.py           # 数据可视化（matplotlib + JSON数据）
│   ├── service.py              # 核心服务（统一入口）
│   ├── cli.py                  # 命令行工具（Click）
│   └── scrapers/               # 采集器
│       ├── __init__.py         # 基类 + 工厂
│       ├── jd_scraper.py       # 京东采集器
│       ├── taobao_scraper.py   # 淘宝采集器
│       └── pdd_scraper.py      # 拼多多采集器
├── templates/                  # Flask模板
│   └── index.html              # 网页前端
├── static/                     # 静态资源
│   ├── css/style.css
│   └── js/app.js
├── app.py                      # Flask Web应用
├── requirements.txt            # 依赖列表
├── run_web.sh                  # Web启动脚本
├── price_scraper_cli.py        # CLI入口
├── ARCHITECTURE.md             # 架构设计文档
└── README.md                   # 本文件
```

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 方式一：命令行使用

**查看支持的平台：**
```bash
python -m price_scraper.cli platforms
```

**搜索商品价格：**
```bash
# 基本使用（默认所有平台，每个平台20条）
python -m price_scraper.cli search 手机

# 指定平台和数量
python -m price_scraper.cli search 耳机 -p jd,taobao,pdd -n 10

# 按销量排序，显示前15条
python -m price_scraper.cli search 笔记本 --sort sales -l 15

# JSON格式输出
python -m price_scraper.cli search 手机 --json
```

**生成图表：**
```bash
python -m price_scraper.cli chart 手机 -o ./output
```

### 方式二：Web网页使用

**启动Web服务：**
```bash
# 方式1：使用启动脚本
./run_web.sh

# 方式2：直接运行
python app.py
```

然后浏览器访问：http://localhost:5000

**网页功能：**
- 输入关键词，选择平台，点击「开始对比」
- 查看统计卡片（最低价、性价比之王、平均价格、最高评分）
- 浏览各平台价格对比柱状图
- 查看价格趋势折线图
- 商品列表支持多种排序方式（价格/销量/评分/性价比）
- 页面加载时自动展示「手机」关键词的演示数据

## 📊 数据示例

### 输入示例
```
关键词：手机
平台：京东、淘宝、拼多多
每平台数量：20
```

### 输出示例（部分）
```
🏆 推荐榜单
------------------------------------------------------------
💰 最低价: ¥1769.39
   商品: 红米 手机 【百亿补贴】正品保障 假一赔十
   平台: 拼多多 | 店铺: 拼多多百亿补贴店

⭐ 性价比之王
   商品: 三星 手机 旗舰款 官方正品 全国联保
   价格: ¥2114.45 | 平台: 淘宝
   销量: 108,908 | 评分: 4.37

📊 价格区间: ¥1769.39 ~ ¥4189.97
📈 平均价格: ¥2520.77
📦 商品总数: 12 件
```

## 🧠 核心算法

### 性价比评分模型

```
综合得分 = 价格得分 * 0.4 + 销量得分 * 0.3 + 评分得分 * 0.3

价格得分 = max(0, 1 - 当前价格 / (均价 * 1.5)) * 100
销量得分 = 当前销量 / 最大销量 * 100
评分得分 = 店铺评分 / 5.0 * 100
```

### 商品去重算法

基于**名称相似度（SequenceMatcher）+ 价格区间**双重判断：
- 名称相似度 ≥ 85%
- 价格差异 < 30%
- 满足以上条件视为同款，保留最低价

## 🔧 技术栈

| 模块 | 技术 |
|------|------|
| 后端框架 | Flask 3.0 |
| CLI框架 | Click 8.x |
| 数据处理 | 原生Python + 类型提示 |
| 前端图表 | Chart.js 4.x（CDN） |
| 后端图表 | matplotlib |
| 爬虫（预留） | requests + BeautifulSoup4 + lxml |

## 📝 架构设计

详细架构设计请参考 [ARCHITECTURE.md](./ARCHITECTURE.md)

## ⚠️ 说明

- 当前版本使用**模拟数据**（`use_mock=True`），便于演示和开发测试
- 真实采集需实现各采集器的 `_real_search()` 方法
- 真实环境请遵守各平台 robots.txt 协议，合理控制请求频率
- 价格趋势数据为模拟生成，实际使用需接入历史价格数据库

## 📄 License

MIT License
