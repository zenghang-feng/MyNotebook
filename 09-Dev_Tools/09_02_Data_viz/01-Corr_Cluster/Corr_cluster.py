import base64
import json
from io import BytesIO

import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pandas import DataFrame
from scipy.cluster import hierarchy
from scipy.cluster.hierarchy import dendrogram


plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams['axes.unicode_minus'] = False  # 防止负号显示为方块


# 1. 读取 Excel 文件（请将 'data.xlsx' 替换为实际路径）
file_path = 'data.xlsx'
df_corr_input = pd.read_excel(file_path, sheet_name=0)  # sheet_name=0 表示第一个工作表

df_corr_input = df_corr_input.apply(pd.to_numeric, errors='coerce')
df_corr_res = df_corr_input.corr()


def corr_plot(plt_type: str, x: pd.DataFrame, shap_values=None, col=None):
    """
    绘制相关性热力图，并基于相关系数矩阵进行层次聚类，展示树状图。
    Parameters
    ----------
    plt_type : str
        绘图类型，目前仅支持 'heat_map'
    x : pd.DataFrame
        输入数据，每列为一个变量
    shap_values : optional
        保留参数，未使用
    col : optional
        保留参数，未使用
    Returns
    -------
    dict
        包含分析项名称和 base64 编码的图片
    """
    global pic_name
    fontsize = 12
    labelpad = 10
    plt.ioff()

    if plt_type != 'heat_map':
        raise ValueError(f"Unsupported plt_type: {plt_type}")

    n_features = x.shape[1]

    # ---------- 若特征数少于 2，无法聚类，退化为普通热力图 ----------
    if n_features < 2:
        pic_name = '工艺参数的皮尔逊相关系数矩阵'
        base_cell_size = 0.6
        min_figsize = 6
        max_figsize = 20
        fig_size = min(max(n_features * base_cell_size + 2, min_figsize), max_figsize)
        fig, ax = plt.subplots(figsize=(fig_size, fig_size * 0.9))
        df_corr = x.corr().round(2)
        df_corr = df_corr.fillna(0)

        if n_features > 30:
            annot_size = 6
        elif n_features > 20:
            annot_size = 8
        elif n_features > 10:
            annot_size = 10
        else:
            annot_size = 12

        sns.heatmap(df_corr,
                    annot=True,
                    cmap='coolwarm',
                    linewidths=0.5,
                    linecolor='gray',
                    annot_kws={'size': annot_size},
                    ax=ax)
        title_size = max(12, fig_size * 1.2)
        ax.set_title(pic_name, fontsize=title_size, pad=20)
        plt.tight_layout()

        buf = BytesIO()
        plt.savefig(buf, format="png", dpi=150, bbox_inches='tight')
        plt.close(fig)
        buf.seek(0)
        img_binary = buf.read()
        img_base64 = base64.b64encode(img_binary).decode('utf-8')
        return {
            "analysisItem": pic_name,
            "analysisResult": f'data:image/png;base64,{img_base64}'
        }

    # ---------- 正常聚类流程 ----------
    pic_name = '工艺参数的皮尔逊相关系数矩阵（层次聚类）'

    # 1. 动态画布尺寸
    base_cell_size = 0.6
    min_figsize = 6
    max_figsize = 20
    fig_size = min(max(n_features * base_cell_size + 2, min_figsize), max_figsize)

    # 2. 计算相关系数矩阵，并填充 NaN
    df_corr = x.corr().round(2)
    df_corr = df_corr.fillna(0)

    # 3. 层次聚类（基于距离 = 1 - |corr|）
    dist = 1 - df_corr.abs()
    if not np.isfinite(dist).all().all():
        raise ValueError("距离矩阵包含非有限值，请检查数据是否包含常数列或缺失值。")
    linkage = hierarchy.linkage(dist, method='average')
    order = hierarchy.leaves_list(linkage)

    # 4. 注释字体大小
    if n_features > 30:
        annot_size = 6
    elif n_features > 20:
        annot_size = 8
    elif n_features > 10:
        annot_size = 10
    else:
        annot_size = 12

    # 5. 绘制带树状图的热图（优化部分）
    g = sns.clustermap(
        df_corr,
        row_linkage=linkage,
        col_linkage=linkage,
        annot=True,
        cmap='coolwarm',
        linewidths=0.5,
        linecolor='gray',
        annot_kws={'size': annot_size},
        figsize=(fig_size, fig_size * 0.9),
        dendrogram_ratio=0.1,
        # cbar_pos=None,
        # cbar_kws={'label': '相关系数'}
    )

    # 6. 设置标题在顶部树状图之上
    title_size = max(12, fig_size * 1.2)
    g.fig.suptitle(pic_name, fontsize=title_size, y=0.98)
    g.fig.subplots_adjust(top=0.95)               # 为标题预留空间

    g.fig.subplots_adjust(left=0.06)
    cax = g.cax
    cax.set_position([0.02, 0.1, 0.01, 0.6])

    row_dendrogram = hierarchy.dendrogram(
        linkage,
        no_plot=True
    )

    column_dendrogram = hierarchy.dendrogram(
        linkage,
        no_plot=True
    )

    # 构造 JSON 数据
    cluster_data = {
        "rowLabels": [
            str(label) for label in df_corr.index
        ],

        "columnLabels": [
            str(label) for label in df_corr.columns
        ],

        # SciPy 聚类后的叶子节点顺序
        "rowLeaves": [
            int(i) for i in order
        ],

        "columnLeaves": [
            int(i) for i in order
        ],

        # 原始相关系数矩阵
        "matrix": [
            [
                round(float(value), 2)
                for value in row
            ]
            for row in df_corr.values
        ],

        # 行树状图
        "rowDendrogram": {
            "icoord": [
                [
                    float(value)
                    for value in coords
                ]
                for coords in row_dendrogram["icoord"]
            ],
            "dcoord": [
                [
                    float(value)
                    for value in coords
                ]
                for coords in row_dendrogram["dcoord"]
            ]
        },

        # 列树状图
        "columnDendrogram": {
            "icoord": [
                [
                    float(value)
                    for value in coords
                ]
                for coords in column_dendrogram["icoord"]
            ],
            "dcoord": [
                [
                    float(value)
                    for value in coords
                ]
                for coords in column_dendrogram["dcoord"]
            ]
        }
    }

    # 输出 JSON 字符串
    json_data = json.dumps(
        cluster_data,
        ensure_ascii=False,
        indent=2
    )

    print("\n================ JSON ================\n")
    # print(json_data)

    plt.show()
    return json_data


res = corr_plot('heat_map', df_corr_input)

# 基于计算得到的相关性系数矩阵，对各列按照相关性系数的大小进行层次聚类，并且在绘制的热力图上画出聚类的层次结构