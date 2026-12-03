# 1、图表数据怎样动态更新
# 2、可视化看板怎样集成到Web页面
# 3、绘制可视化看板。设置筛选和联动
# 4、读取大数据量页面加载效率的问题


# 数据可视化看板的数据是中国各个省份历年的出生人口数据
# 数据可视化看板的第一个筛选项是年份，可以进行年份的范围筛选，例如筛选1978到2012年
# 数据可视化看板的第二个筛选项是省份，可以单选或者多选几个省份查看对应的数据
# 看板的第一个组件是原始数据的明细表
# 看板的第二个组件是条形图，横坐标是各个省份，纵坐标是对应筛选条件下各个省份分别对应的出生人口的总和
# 看板的第三个组件是折线图，横坐标是年份，纵坐标是对应筛选条件下各个年份的出生人口数据总和
# 看板的第四个组件是饼图，显示对应筛选条件下各个省份出生人口的占比
# 使用fastapi、pyecharts制作数据可视化看板，运行fastapi服务后点击对应的链接可以打开pyecharts的可视化看板

# -*- coding: utf-8 -*-
"""
基于模拟的钢材生产数据，使用 pyecharts 构建一个数据看板：
    1. 折线图 —— 横轴为生产日期，纵轴为筛选条件下各日期的产量求和
    2. 明细数据表 —— pyecharts Table

三个筛选条件同时作用于折线图和表格：
    ① 生产日期 —— 时间范围筛选（起止日期）
    ② 钢种名称 —— 下拉多选
    ③ 客户名称 —— 下拉多选

运行后生成文件：钢材生产数据看板.html
"""

import json
import random
from datetime import date, timedelta

import numpy as np
import pandas as pd
from pyecharts import options as opts
from pyecharts.charts import Line
from pyecharts.components import Table

# ============================================================
# 一、生成模拟数据
# ============================================================
random.seed(2024)
np.random.seed(2024)

STEEL_GRADES = [
    "Q235B", "Q345B", "Q390A", "Q420C", "20#",
    "45#", "40Cr", "65Mn", "DC01", "HRB400E",
]

CUSTOMERS = [
    "上海宝钢贸易有限公司", "江苏沙钢集团", "浙江中天钢铁", "山东莱芜钢铁",
    "广东韶关钢铁", "河北津西钢铁", "天津新宇钢铁", "湖北武钢资源",
    "辽宁鞍钢股份", "福建三宝钢铁",
]

START_DATE = date(2024, 1, 1)
END_DATE = date(2024, 12, 31)
DAYS_SPAN = (END_DATE - START_DATE).days
N_ROWS = 1000

records = []
for _ in range(N_ROWS):
    grade = random.choice(STEEL_GRADES)
    prod_date = START_DATE + timedelta(days=random.randint(0, DAYS_SPAN))
    customer = random.choice(CUSTOMERS)
    output = float(np.clip(np.random.normal(loc=200, scale=80), 5, 800))
    output = round(output, 2)
    records.append({
        "钢种名称": grade,
        "生产日期": prod_date,
        "客户名称": customer,
        "产量": output,
    })

df = pd.DataFrame(records, columns=["钢种名称", "生产日期", "客户名称", "产量"])
df = df.sort_values(by="生产日期").reset_index(drop=True)

# ============================================================
# 二、转换为前端可用的 JSON 数据
# ============================================================
data_records = []
for g, d, c, o in zip(df["钢种名称"], df["生产日期"], df["客户名称"], df["产量"]):
    data_records.append({
        "grade": g,
        "date": d.strftime("%Y-%m-%d") if hasattr(d, "strftime") else str(d),
        "customer": c,
        "output": round(float(o), 2),
    })
json_data = json.dumps(data_records, ensure_ascii=False)

# ============================================================
# 三、生成明细表骨架（pyecharts Table）
# ============================================================
headers = ["钢种名称", "生产日期", "客户名称", "产量（吨）"]
table = Table()
table.add(headers, [["—", "—", "—", "—"]], table_width="100%")
table_html = table.render_embed()

# ============================================================
# 四、生成折线图骨架（pyecharts Line）
#    初始数据为全量按日期聚合，之后由前端 JS 动态更新
# ============================================================
daily_agg = df.groupby("生产日期")["产量"].sum().sort_index()
x_data = [
    d.strftime("%Y-%m-%d") if hasattr(d, "strftime") else str(d)
    for d in daily_agg.index
]
y_data = [round(float(v), 2) for v in daily_agg.values.tolist()]
init_total = round(sum(y_data), 2)

line = (
    Line(init_opts=opts.InitOpts(width="100%", height="380px"))
    .add_xaxis(x_data)
    .add_yaxis(
        series_name="产量合计（吨）",
        y_axis=y_data,
        is_smooth=True,
        is_symbol_show=False,
        label_opts=opts.LabelOpts(is_show=False),
        linestyle_opts=opts.LineStyleOpts(width=2, color="#409EFF"),
        itemstyle_opts=opts.ItemStyleOpts(color="#409EFF"),
        areastyle_opts=opts.AreaStyleOpts(opacity=0.12, color="#409EFF"),
    )
    .set_global_opts(
        title_opts=opts.TitleOpts(
            title="按生产日期汇总的产量",
            subtitle="合计产量：%.2f 吨" % init_total,
            pos_left="center",
        ),
        tooltip_opts=opts.TooltipOpts(trigger="axis", axis_pointer_type="line"),
        xaxis_opts=opts.AxisOpts(
            type_="category",
            name="生产日期",
            name_location="middle",
            name_gap=32,
            boundary_gap=False,
            axislabel_opts=opts.LabelOpts(rotate=45, interval=0, font_size=11),
        ),
        yaxis_opts=opts.AxisOpts(
            name="产量（吨）",
            type_="value",
            name_gap=18,
            axislabel_opts=opts.LabelOpts(font_size=11),
        ),
        # ✅ 已移除 grid_opts，Line 的 set_global_opts 不支持该参数
        datazoom_opts=[
            opts.DataZoomOpts(type_="inside", range_start=0, range_end=100),
            opts.DataZoomOpts(
                type_="slider",
                pos_bottom="2%",
                range_start=0,
                range_end=100,
                height=18,
            ),
        ],
        legend_opts=opts.LegendOpts(is_show=False),
    )
)

# ✅ 通过直接修改 options 字典来调整绘图区域边距（ECharts 原生键名）
line.options["grid"] = {
    "left": "5%",
    "right": "4%",
    "bottom": "20%",
    "top": "20%",
    "containLabel": True,
}

line_html = line.render_embed()
chart_id = line.chart_id

# ============================================================
# 五、拼装完整 HTML 页面
# ============================================================
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>钢材生产数据看板</title>
<style>
    * { box-sizing: border-box; }
    body {
        font-family: "Microsoft YaHei", "PingFang SC", "Helvetica Neue", Arial, sans-serif;
        margin: 0;
        padding: 20px;
        background: #f5f7fa;
        color: #333;
    }
    .page-title {
        font-size: 20px;
        font-weight: 600;
        margin-bottom: 16px;
        color: #303133;
    }
    /* ----------------- 筛选栏 ----------------- */
    .filter-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 18px;
        align-items: flex-end;
        background: #fff;
        padding: 16px 20px;
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
        margin-bottom: 16px;
    }
    .filter-item { display: flex; flex-direction: column; gap: 6px; }
    .filter-item > label {
        font-size: 13px;
        color: #909399;
        font-weight: 500;
    }
    .date-range {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 14px;
        color: #909399;
    }
    input[type="date"] {
        padding: 6px 10px;
        border: 1px solid #dcdfe6;
        border-radius: 4px;
        font-size: 14px;
        font-family: inherit;
        color: #333;
        outline: none;
        background: #fff;
    }
    input[type="date"]:focus { border-color: #409eff; }

    /* ----------------- 下拉多选 ----------------- */
    .dropdown { position: relative; }
    .dropdown-btn {
        min-width: 170px;
        max-width: 240px;
        padding: 6px 30px 6px 10px;
        border: 1px solid #dcdfe6;
        border-radius: 4px;
        background: #fff;
        font-size: 14px;
        font-family: inherit;
        color: #333;
        text-align: left;
        cursor: pointer;
        position: relative;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        outline: none;
    }
    .dropdown-btn:hover { border-color: #c0c4cc; }
    .dropdown.open .dropdown-btn { border-color: #409eff; }
    .dropdown-btn::after {
        content: "▾";
        position: absolute;
        right: 10px;
        top: 50%;
        transform: translateY(-50%);
        color: #909399;
        font-size: 12px;
    }
    .dropdown-panel {
        display: none;
        position: absolute;
        top: calc(100% + 4px);
        left: 0;
        min-width: 240px;
        max-height: 300px;
        overflow-y: auto;
        background: #fff;
        border: 1px solid #e4e7ed;
        border-radius: 4px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.12);
        z-index: 200;
        padding: 6px 0;
    }
    .dropdown.open .dropdown-panel { display: block; }
    .panel-actions {
        display: flex;
        gap: 14px;
        padding: 4px 12px 8px;
        border-bottom: 1px solid #f0f0f0;
        margin-bottom: 4px;
    }
    .panel-actions a {
        font-size: 13px;
        color: #409eff;
        text-decoration: none;
        cursor: pointer;
    }
    .panel-actions a:hover { text-decoration: underline; }
    .panel-list label {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 6px 12px;
        font-size: 14px;
        cursor: pointer;
        white-space: nowrap;
    }
    .panel-list label:hover { background: #f5f7fa; }
    .panel-list input[type="checkbox"] { margin: 0; cursor: pointer; }

    /* ----------------- 按钮与统计 ----------------- */
    .reset-btn {
        padding: 6px 18px;
        border: 1px solid #dcdfe6;
        border-radius: 4px;
        background: #fff;
        font-size: 14px;
        font-family: inherit;
        color: #333;
        cursor: pointer;
        outline: none;
    }
    .reset-btn:hover { border-color: #409eff; color: #409eff; }
    .count-info {
        font-size: 14px;
        color: #909399;
        margin-left: auto;
        white-space: nowrap;
    }

    /* ----------------- 图表卡片 ----------------- */
    .chart-wrap {
        background: #fff;
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
        padding: 12px 16px 8px;
        margin-bottom: 16px;
    }

    /* ----------------- 表格卡片 ----------------- */
    .table-wrap {
        background: #fff;
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
        padding: 12px 16px;
        max-height: 65vh;
        overflow: auto;
    }
    .table-wrap table {
        width: 100% !important;
        border-collapse: collapse !important;
        font-size: 14px;
    }
    .table-wrap thead th {
        position: sticky;
        top: 0;
        background: #f5f7fa !important;
        padding: 10px 8px !important;
        font-weight: 600;
        color: #303133;
        border-bottom: 1px solid #e4e7ed !important;
        z-index: 5;
        text-align: center;
    }
    .table-wrap tbody td {
        padding: 8px !important;
        border-bottom: 1px solid #f2f3f5 !important;
        text-align: center;
        color: #606266;
    }
    .table-wrap tbody tr:hover td { background: #f5f9ff; }
    .empty-row td {
        padding: 30px 0 !important;
        color: #c0c4cc;
        font-size: 14px;
    }
</style>
</head>
<body>

<div class="page-title">钢材生产数据看板</div>

<!-- ==================== 筛选栏 ==================== -->
<div class="filter-bar">

    <!-- 筛选条件 1：生产日期（时间范围） -->
    <div class="filter-item">
        <label>生产日期</label>
        <div class="date-range">
            <input type="date" id="startDate">
            <span>至</span>
            <input type="date" id="endDate">
        </div>
    </div>

    <!-- 筛选条件 2：钢种名称（下拉多选） -->
    <div class="filter-item">
        <label>钢种名称</label>
        <div class="dropdown" id="gradeDropdown">
            <button type="button" class="dropdown-btn" id="gradeBtn">全部钢种</button>
            <div class="dropdown-panel">
                <div class="panel-actions">
                    <a data-group="grade" data-act="all">全选</a>
                    <a data-group="grade" data-act="none">全不选</a>
                </div>
                <div class="panel-list" id="gradeList"></div>
            </div>
        </div>
    </div>

    <!-- 筛选条件 3：客户名称（下拉多选） -->
    <div class="filter-item">
        <label>客户名称</label>
        <div class="dropdown" id="customerDropdown">
            <button type="button" class="dropdown-btn" id="customerBtn">全部客户</button>
            <div class="dropdown-panel">
                <div class="panel-actions">
                    <a data-group="customer" data-act="all">全选</a>
                    <a data-group="customer" data-act="none">全不选</a>
                </div>
                <div class="panel-list" id="customerList"></div>
            </div>
        </div>
    </div>

    <button type="button" class="reset-btn" id="resetBtn">重置筛选</button>
    <span class="count-info" id="countInfo"></span>
</div>

<!-- ==================== 折线图（pyecharts 渲染） ==================== -->
<div class="chart-wrap">
__LINE_HTML__
</div>

<!-- ==================== 明细数据表（pyecharts 渲染） ==================== -->
<div class="table-wrap" id="tableWrap">
__TABLE_HTML__
</div>

<!-- ==================== 筛选逻辑 ==================== -->
<script>
(function () {
    "use strict";

    // ---------- 原始数据 ----------
    const DATA = __DATA_JSON__;

    // ---------- 全局元素 ----------
    const startDateEl    = document.getElementById("startDate");
    const endDateEl      = document.getElementById("endDate");
    const gradeBtn       = document.getElementById("gradeBtn");
    const customerBtn    = document.getElementById("customerBtn");
    const gradeListEl    = document.getElementById("gradeList");
    const customerListEl = document.getElementById("customerList");
    const countInfo      = document.getElementById("countInfo");
    const tableWrap      = document.getElementById("tableWrap");

    // ---------- 获取表格 tbody ----------
    let tbody = tableWrap.querySelector("table tbody");
    if (!tbody) {
        tbody = document.createElement("tbody");
        tableWrap.querySelector("table").appendChild(tbody);
    }

    // ---------- 获取 pyecharts 折线图实例 ----------
    const lineChartDom = document.getElementById("__CHART_ID__");
    const lineChart = (lineChartDom && window.echarts)
        ? echarts.getInstanceByDom(lineChartDom)
        : null;

    // ---------- 选项来源 ----------
    const allGrades    = Array.from(new Set(DATA.map(r => r.grade))).sort();
    const allCustomers = Array.from(new Set(DATA.map(r => r.customer))).sort();
    const allDates     = DATA.map(r => r.date).sort();
    const minDate = allDates.length ? allDates[0] : "";
    const maxDate = allDates.length ? allDates[allDates.length - 1] : "";

    // 初始化日期范围
    startDateEl.min = minDate;  startDateEl.max = maxDate;
    endDateEl.min   = minDate;  endDateEl.max   = maxDate;
    startDateEl.value = minDate;
    endDateEl.value   = maxDate;

    // ---------- 构建多选列表 ----------
    function buildCheckboxList(container, values, group) {
        container.innerHTML = values.map(function (v) {
            return '<label><input type="checkbox" data-group="' + group +
                   '" value="' + v + '" checked> ' + v + '</label>';
        }).join("");
    }
    buildCheckboxList(gradeListEl, allGrades, "grade");
    buildCheckboxList(customerListEl, allCustomers, "customer");

    // ---------- 下拉面板开关 ----------
    function setupDropdown(dropdownId, btn) {
        const dropdown = document.getElementById(dropdownId);
        btn.addEventListener("click", function (e) {
            e.stopPropagation();
            const isOpen = dropdown.classList.contains("open");
            closeAllDropdowns();
            if (!isOpen) { dropdown.classList.add("open"); }
        });
        dropdown.querySelector(".dropdown-panel").addEventListener("click", function (e) {
            e.stopPropagation();
        });
    }
    function closeAllDropdowns() {
        document.querySelectorAll(".dropdown.open").forEach(function (d) {
            d.classList.remove("open");
        });
    }
    setupDropdown("gradeDropdown", gradeBtn);
    setupDropdown("customerDropdown", customerBtn);
    document.addEventListener("click", closeAllDropdowns);

    // ---------- 全选 / 全不选 ----------
    document.querySelectorAll(".panel-actions a").forEach(function (a) {
        a.addEventListener("click", function (e) {
            e.stopPropagation();
            const group = this.dataset.group;
            const act   = this.dataset.act;
            document.querySelectorAll('input[data-group="' + group + '"]').forEach(function (el) {
                el.checked = (act === "all");
            });
            applyFilter();
        });
    });

    // ---------- 已勾选值 ----------
    function getChecked(group) {
        return Array.prototype.slice
            .call(document.querySelectorAll('input[data-group="' + group + '"]:checked'))
            .map(function (el) { return el.value; });
    }

    // ---------- 更新按钮文字 ----------
    function updateBtnText(btn, checkedCount, total, allText) {
        if (checkedCount === 0) {
            btn.textContent = "未选择";
        } else if (checkedCount === total) {
            btn.textContent = allText;
        } else {
            btn.textContent = "已选 " + checkedCount + " / " + total + " 项";
        }
    }

    // ---------- 渲染明细表 ----------
    function renderTable(rows) {
        if (rows.length === 0) {
            tbody.innerHTML =
                '<tr class="empty-row"><td colspan="4">暂无符合筛选条件的数据</td></tr>';
            return;
        }
        tbody.innerHTML = rows.map(function (r) {
            return "<tr>" +
                   "<td>" + r.grade + "</td>" +
                   "<td>" + r.date + "</td>" +
                   "<td>" + r.customer + "</td>" +
                   "<td>" + r.output.toFixed(2) + "</td>" +
                   "</tr>";
        }).join("");
    }

    // ---------- 渲染折线图（按日期聚合产量） ----------
    function renderLineChart(rows) {
        if (!lineChart) { return; }
        const dailyMap = {};
        let total = 0;
        rows.forEach(function (r) {
            dailyMap[r.date] = (dailyMap[r.date] || 0) + r.output;
            total += r.output;
        });
        const dates = Object.keys(dailyMap).sort();
        const vals  = dates.map(function (d) {
            return Math.round(dailyMap[d] * 100) / 100;
        });
        lineChart.setOption({
            title: {
                subtext: "合计产量：" + total.toFixed(2) + " 吨（" + rows.length + " 条记录）"
            },
            xAxis: { data: dates },
            series: [{ data: vals }]
        });
    }

    // ---------- 核心筛选逻辑 ----------
    function applyFilter() {
        const start = startDateEl.value;
        const end   = endDateEl.value;
        const grades    = getChecked("grade");
        const customers = getChecked("customer");

        const filtered = DATA.filter(function (r) {
            if (start && r.date < start) { return false; }
            if (end   && r.date > end)   { return false; }
            if (grades.indexOf(r.grade) === -1) { return false; }
            if (customers.indexOf(r.customer) === -1) { return false; }
            return true;
        });

        renderTable(filtered);
        renderLineChart(filtered);

        countInfo.textContent = "当前显示 " + filtered.length + " / " + DATA.length + " 条记录";
        updateBtnText(gradeBtn, grades.length, allGrades.length, "全部钢种");
        updateBtnText(customerBtn, customers.length, allCustomers.length, "全部客户");
    }

    // ---------- 事件绑定 ----------
    startDateEl.addEventListener("change", applyFilter);
    endDateEl.addEventListener("change", applyFilter);
    document.querySelectorAll("input[data-group]").forEach(function (el) {
        el.addEventListener("change", applyFilter);
    });

    document.getElementById("resetBtn").addEventListener("click", function () {
        startDateEl.value = minDate;
        endDateEl.value   = maxDate;
        document.querySelectorAll("input[data-group]").forEach(function (el) {
            el.checked = true;
        });
        applyFilter();
    });

    // ---------- 初始化 ----------
    applyFilter();
})();
</script>
</body>
</html>
"""

# ============================================================
# 六、替换占位符并输出文件
# ============================================================
html = (
    HTML_TEMPLATE
    .replace("__LINE_HTML__", line_html)
    .replace("__TABLE_HTML__", table_html)
    .replace("__DATA_JSON__", json_data)
    .replace("__CHART_ID__", chart_id)
)

output_file = "钢材生产数据看板.html"
with open(output_file, "w", encoding="utf-8") as f:
    f.write(html)

print("数据行数：", len(df))
print("按日期聚合点数：", len(x_data))
print("HTML 文件已生成：", output_file)
print("请用浏览器打开该文件查看折线图与表格联动筛选效果。")