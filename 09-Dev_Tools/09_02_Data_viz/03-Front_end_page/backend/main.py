# backend/main.py
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import random
from datetime import datetime

app = FastAPI(title="中国各省出生人口数据看板 API")

# 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 模拟省份列表
PROVINCES = [
    "北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江",
    "上海", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南",
    "湖北", "湖南", "广东", "广西", "海南", "重庆", "四川", "贵州",
    "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆"
]

# 生成模拟数据：年份范围 1970-2023，每个省份每年一个出生人口数
# 数据格式：{年份: {省份: 出生人口(万人)}}
def generate_mock_data():
    data = {}
    random.seed(42)  # 固定种子保证数据一致性
    for year in range(1970, 2024):
        data[year] = {}
        for province in PROVINCES:
            # 模拟出生人口：基础值 + 年份趋势 + 省份差异 + 随机波动
            base = 50  # 基础值（万人）
            # 省份差异：广东、河南、山东等人口大省基数更高
            province_factor = {
                "广东": 2.5, "河南": 2.2, "山东": 2.0, "四川": 1.8,
                "江苏": 1.6, "河北": 1.5, "湖南": 1.4, "安徽": 1.3,
                "湖北": 1.2, "浙江": 1.1, "广西": 1.1, "云南": 1.0,
                "江西": 0.9, "辽宁": 0.8, "福建": 0.8, "陕西": 0.8,
                "贵州": 0.8, "山西": 0.7, "重庆": 0.7, "黑龙江": 0.6,
                "吉林": 0.5, "甘肃": 0.5, "内蒙古": 0.4, "新疆": 0.4,
                "上海": 0.4, "北京": 0.4, "天津": 0.3, "海南": 0.3,
                "宁夏": 0.2, "青海": 0.15, "西藏": 0.1
            }.get(province, 0.5)
            # 年份趋势：1970-1987 较高，1988-2000 略降，2001-2015 平稳，2016-2023 下降
            if year <= 1987:
                year_factor = 1.2
            elif year <= 2000:
                year_factor = 1.0
            elif year <= 2015:
                year_factor = 0.9
            else:
                year_factor = 0.7
            # 随机波动 ±20%
            noise = random.uniform(0.8, 1.2)
            value = round(base * province_factor * year_factor * noise, 2)
            data[year][province] = value
    return data

MOCK_DATA = generate_mock_data()

# 获取所有年份列表
@app.get("/api/years")
def get_years():
    return {"years": sorted(MOCK_DATA.keys())}

# 获取所有省份列表
@app.get("/api/provinces")
def get_provinces():
    return {"provinces": PROVINCES}

# 核心查询接口：根据年份范围和省份列表返回明细数据
@app.get("/api/data")
def get_data(
    start_year: int = Query(1978, ge=1970, le=2023),
    end_year: int = Query(2012, ge=1970, le=2023),
    provinces: Optional[List[str]] = Query(None)
):
    if start_year > end_year:
        start_year, end_year = end_year, start_year
    # 如果未指定省份，则默认返回所有省份
    selected_provinces = provinces if provinces else PROVINCES
    # 过滤有效省份
    selected_provinces = [p for p in selected_provinces if p in PROVINCES]

    # 构建明细数据列表
    details = []
    for year in range(start_year, end_year + 1):
        if year not in MOCK_DATA:
            continue
        for province in selected_provinces:
            if province in MOCK_DATA[year]:
                details.append({
                    "year": year,
                    "province": province,
                    "births": MOCK_DATA[year][province]
                })

    # 按年份和省份排序
    details.sort(key=lambda x: (x["year"], x["province"]))

    # 计算各维度汇总数据
    # 1. 条形图：各省份出生人口总和
    province_sum = {}
    for item in details:
        province_sum[item["province"]] = province_sum.get(item["province"], 0) + item["births"]
    bar_data = [{"province": k, "total": round(v, 2)} for k, v in province_sum.items()]
    bar_data.sort(key=lambda x: x["total"], reverse=True)

    # 2. 折线图：各年份出生人口总和
    year_sum = {}
    for item in details:
        year_sum[item["year"]] = year_sum.get(item["year"], 0) + item["births"]
    line_data = [{"year": k, "total": round(v, 2)} for k, v in sorted(year_sum.items())]

    # 3. 饼图：各省份出生人口占比
    total_all = sum(province_sum.values())
    pie_data = []
    for province, total in province_sum.items():
        pie_data.append({
            "province": province,
            "total": round(total, 2),
            "percentage": round((total / total_all) * 100, 2) if total_all > 0 else 0
        })
    pie_data.sort(key=lambda x: x["total"], reverse=True)

    return {
        "details": details,
        "bar": bar_data,
        "line": line_data,
        "pie": pie_data,
        "summary": {
            "total_births": round(total_all, 2),
            "year_range": f"{start_year}-{end_year}",
            "provinces_count": len(selected_provinces)
        }
    }

# 健康检查
@app.get("/api/health")
def health():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)