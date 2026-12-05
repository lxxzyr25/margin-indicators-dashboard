# 两融账户指标与沪深300对比

一个可部署到 GitHub Pages 的静态图表，按交易日期对比：

- 平均维持担保比例（东方财富 `zhtjday.html`）
- 融资余额占流通市值比（东方财富 `total.html`）
- 沪深300收盘点位（东方财富两融历史汇总中的 `NEW` 字段）

图表支持最近 60 / 120 / 250 个交易日和全部历史，并可用鼠标滚轮缩放、拖动平移。每个指标使用独立纵轴，悬停可查看同一日期的数值。

## 运行

```bash
python refresh.py
```

脚本从东方财富公开数据中心分页获取历史数据，按日期合并，写入 `data.json`。无需 Python 第三方依赖。打开 `index.html` 需要通过 HTTP 服务：

```bash
python -m http.server 8000
```

然后访问 `http://localhost:8000/`。图表使用 ECharts CDN，需要浏览器可访问 jsDelivr。

## 自动更新与 GitHub Pages

仓库包含 GitHub Actions 工作流，每个工作日北京时间 16:30 拉取并提交 `data.json`，也支持手动运行。开启仓库 Settings → Pages，选择 `main` 分支根目录即可发布。

## 数据字段与口径

| 图表名称 | 数据源字段 | 页面/报表 |
| --- | --- | --- |
| 平均维持担保比例 | `AVG_GUARANTEE_RATIO` | [融资融券账户统计](https://data.eastmoney.com/rzrq/zhtjday.html) |
| 融资余额占流通市值比 | `RZYEZB` | [融资融券交易总量](https://data.eastmoney.com/rzrq/total.html) |
| 沪深300收盘 | `NEW` | 东方财富 `RPTA_RZRQ_LSHJ` 历史汇总 |

两个比率沿用数据源给出的数值和单位，不在本项目里重算。两组数据按交易日期做左连接，因此任一来源暂未披露时，该日期对应曲线会留空。源接口和字段属于东方财富公开网页数据，接口变更可能需要更新抓取脚本。

数据仅供观察，不构成投资建议。

