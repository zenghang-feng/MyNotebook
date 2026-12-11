// frontend/src/App.js
import React, { useState, useEffect, useCallback } from 'react';
import {
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts';
import './App.css';

const API_BASE = 'http://localhost:8000/api';

// 颜色调色板
const COLORS = [
  '#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8',
  '#82CA9D', '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4',
  '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE',
  '#85C1E9', '#F0B27A', '#A9DFBF', '#F1948A', '#AED6F1'
];

function App() {
  const [allYears, setAllYears] = useState([]);
  const [allProvinces, setAllProvinces] = useState([]);
  const [startYear, setStartYear] = useState(1978);
  const [endYear, setEndYear] = useState(2012);
  const [selectedProvinces, setSelectedProvinces] = useState([]);
  const [data, setData] = useState({
    details: [],
    bar: [],
    line: [],
    pie: [],
    summary: { total_births: 0, year_range: '', provinces_count: 0 }
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // 初始化：获取年份和省份列表
  useEffect(() => {
    const fetchMeta = async () => {
      try {
        const [yearsRes, provincesRes] = await Promise.all([
          fetch(`${API_BASE}/years`),
          fetch(`${API_BASE}/provinces`)
        ]);
        const yearsData = await yearsRes.json();
        const provincesData = await provincesRes.json();
        setAllYears(yearsData.years);
        setAllProvinces(provincesData.provinces);
        // 默认选中所有省份
        setSelectedProvinces(provincesData.provinces);
      } catch (err) {
        setError('获取基础数据失败，请确保后端服务已启动');
        console.error(err);
      }
    };
    fetchMeta();
  }, []);

  // 查询数据
  const fetchData = useCallback(async () => {
    if (startYear > endYear) {
      setError('开始年份不能大于结束年份');
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({
        start_year: startYear,
        end_year: endYear
      });
      // 如果选中的省份数量不等于全部省份，则传递省份参数
      if (selectedProvinces.length > 0 && selectedProvinces.length < allProvinces.length) {
        selectedProvinces.forEach(p => params.append('provinces', p));
      }
      const res = await fetch(`${API_BASE}/data?${params}`);
      if (!res.ok) throw new Error('请求失败');
      const result = await res.json();
      setData(result);
    } catch (err) {
      setError('获取数据失败，请检查后端服务');
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [startYear, endYear, selectedProvinces, allProvinces]);

  // 当筛选条件变化时自动查询（防抖可后续添加）
  useEffect(() => {
    if (allYears.length > 0) {
      fetchData();
    }
  }, [fetchData, allYears]);

  // 省份多选处理
  const toggleProvince = (province) => {
    setSelectedProvinces(prev => {
      if (prev.includes(province)) {
        // 至少保留一个省份
        if (prev.length === 1) return prev;
        return prev.filter(p => p !== province);
      } else {
        return [...prev, province];
      }
    });
  };

  // 全选/取消全选
  const toggleAllProvinces = () => {
    if (selectedProvinces.length === allProvinces.length) {
      setSelectedProvinces([allProvinces[0]]); // 至少保留一个
    } else {
      setSelectedProvinces([...allProvinces]);
    }
  };

  // 格式化数字
  const formatNumber = (num) => {
    if (num >= 10000) return (num / 10000).toFixed(2) + ' 亿';
    if (num >= 1000) return (num / 1000).toFixed(2) + ' 千万';
    return num.toFixed(2) + ' 万';
  };

  // 自定义Tooltip
  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="custom-tooltip">
          <p className="label">{label}</p>
          {payload.map((entry, index) => (
            <p key={index} style={{ color: entry.color }}>
              {entry.name}: {formatNumber(entry.value)}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  // 饼图Tooltip
  const PieTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="custom-tooltip">
          <p className="label">{data.province}</p>
          <p>出生人口: {formatNumber(data.total)}</p>
          <p>占比: {data.percentage}%</p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="dashboard">
      <header className="header">
        <h1>📊 中国各省份历年出生人口数据看板</h1>
        <p className="subtitle">数据范围：1970 - 2023 | 模拟数据仅供参考</p>
      </header>

      {/* 筛选区域 */}
      <section className="filters">
        <div className="filter-group">
          <h3>📅 年份范围筛选</h3>
          <div className="year-range">
            <label>
              开始年份：
              <select
                value={startYear}
                onChange={(e) => setStartYear(Number(e.target.value))}
              >
                {allYears.map(y => (
                  <option key={y} value={y}>{y}</option>
                ))}
              </select>
            </label>
            <span className="range-separator">至</span>
            <label>
              结束年份：
              <select
                value={endYear}
                onChange={(e) => setEndYear(Number(e.target.value))}
              >
                {allYears.map(y => (
                  <option key={y} value={y}>{y}</option>
                ))}
              </select>
            </label>
          </div>
        </div>

        <div className="filter-group">
          <div className="provinces-header">
            <h3>🗺️ 省份筛选（可多选）</h3>
            <button className="toggle-all-btn" onClick={toggleAllProvinces}>
              {selectedProvinces.length === allProvinces.length ? '取消全选' : '全选'}
            </button>
          </div>
          <div className="province-grid">
            {allProvinces.map(province => (
              <label
                key={province}
                className={`province-checkbox ${selectedProvinces.includes(province) ? 'selected' : ''}`}
              >
                <input
                  type="checkbox"
                  checked={selectedProvinces.includes(province)}
                  onChange={() => toggleProvince(province)}
                />
                {province}
              </label>
            ))}
          </div>
          <p className="selected-count">已选择 {selectedProvinces.length} 个省份</p>
        </div>
      </section>

      {/* 状态提示 */}
      {loading && <div className="status loading">⏳ 数据加载中...</div>}
      {error && <div className="status error">❌ {error}</div>}

      {/* 汇总信息 */}
      {!loading && !error && data.summary && (
        <section className="summary">
          <div className="summary-card">
            <span className="summary-label">总出生人口</span>
            <span className="summary-value">{formatNumber(data.summary.total_births)}</span>
          </div>
          <div className="summary-card">
            <span className="summary-label">年份范围</span>
            <span className="summary-value">{data.summary.year_range}</span>
          </div>
          <div className="summary-card">
            <span className="summary-label">省份数量</span>
            <span className="summary-value">{data.summary.provinces_count} 个</span>
          </div>
        </section>
      )}

      {/* 图表区域 */}
      {!loading && !error && (
        <section className="charts">
          {/* 明细表 */}
          <div className="chart-card full-width">
            <h2>📋 原始数据明细表</h2>
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>年份</th>
                    <th>省份</th>
                    <th>出生人口（万人）</th>
                  </tr>
                </thead>
                <tbody>
                  {data.details.length > 0 ? (
                    data.details.map((item, idx) => (
                      <tr key={idx}>
                        <td>{item.year}</td>
                        <td>{item.province}</td>
                        <td className="number">{item.births.toFixed(2)}</td>
                      </tr>
                    ))
                  ) : (
                    <tr><td colSpan="3" className="empty">暂无数据</td></tr>
                  )}
                </tbody>
              </table>
            </div>
            <p className="table-hint">共 {data.details.length} 条记录</p>
          </div>

          {/* 条形图 */}
          <div className="chart-card">
            <h2>📊 各省份出生人口总和</h2>
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={data.bar} margin={{ top: 20, right: 30, left: 20, bottom: 60 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis
                  dataKey="province"
                  angle={-45}
                  textAnchor="end"
                  interval={0}
                  height={80}
                  tick={{ fontSize: 12 }}
                />
                <YAxis
                  tickFormatter={(v) => v >= 1000 ? (v/1000).toFixed(0) + 'k' : v}
                />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="total" name="出生人口总和" fill="#0088FE" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* 折线图 */}
          <div className="chart-card">
            <h2>📈 各年份出生人口总和</h2>
            <ResponsiveContainer width="100%" height={400}>
              <LineChart data={data.line} margin={{ top: 20, right: 30, left: 20, bottom: 30 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="year" />
                <YAxis
                  tickFormatter={(v) => v >= 1000 ? (v/1000).toFixed(0) + 'k' : v}
                />
                <Tooltip content={<CustomTooltip />} />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="total"
                  name="出生人口总和"
                  stroke="#00C49F"
                  strokeWidth={2}
                  dot={{ r: 3 }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* 饼图 */}
          <div className="chart-card full-width">
            <h2>🥧 各省份出生人口占比</h2>
            <ResponsiveContainer width="100%" height={500}>
              <PieChart>
                <Pie
                  data={data.pie}
                  cx="50%"
                  cy="50%"
                  labelLine={true}
                  label={({ province, percentage }) =>
                    percentage > 2 ? `${province} ${percentage}%` : ''
                  }
                  outerRadius={180}
                  innerRadius={80}
                  fill="#8884d8"
                  dataKey="total"
                  nameKey="province"
                >
                  {data.pie.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip content={<PieTooltip />} />
                <Legend
                  layout="vertical"
                  align="right"
                  verticalAlign="middle"
                  wrapperStyle={{ fontSize: 12 }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </section>
      )}

      <footer className="footer">
        <p>数据可视化看板 | 后端: FastAPI | 前端: React + Recharts</p>
      </footer>
    </div>
  );
}

export default App;