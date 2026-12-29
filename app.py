import streamlit as st

st.set_page_config(page_title="颜料未干 · 数字油画小展", page_icon="🎨", layout="wide")

# ==================== 0. 版式与配色（加分项：自行设计，不停留在默认界面）====================
st.markdown("""
<style>
.stApp { background: #F2EFE6; }
.kicker { color: #A9714B; font-size: 12px; letter-spacing: 3px; margin: 6px 0 10px; }
h1 { color: #4A3B32; letter-spacing: 2px; }
h2, h3 { color: #4A3B32; letter-spacing: 1px; }
div[data-testid="stMetricValue"] { color: #2E3A59; }
.stButton > button {
    background: #A9714B; color: #F2EFE6;
    border: none; border-radius: 2px; padding: 4px 16px;
}
.stButton > button:hover { background: #2E3A59; color: #F2EFE6; }
hr { border-color: #D8CBB8; }

/* 柱状图 */
.chart-row { display: flex; gap: 26px; height: 176px; align-items: flex-end;
             border-bottom: 1px solid #D8CBB8; padding: 0 8px; }
.chart-col { flex: 1; display: flex; flex-direction: column;
             justify-content: flex-end; align-items: center; }
.chart-num { color: #4A3B32; font-size: 13px; margin-bottom: 4px; }
.chart-bar { width: 58%; min-height: 2px; border-radius: 2px 2px 0 0;
             background: linear-gradient(180deg, #C5875F 0%, #A9714B 100%); }
.chart-labels { display: flex; gap: 26px; margin-top: 7px; padding: 0 8px; }
.chart-labels div { flex: 1; text-align: center; color: #6B5A4C; font-size: 12px; }

/* 环形图图例 */
.legend { display: flex; gap: 22px; margin-top: 8px; flex-wrap: wrap; }
.legend-item { display: flex; align-items: center; gap: 6px; color: #4A3B32; font-size: 13px; }
.dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
</style>
""", unsafe_allow_html=True)

# ==================== 1. 数据段：新增作品只改这里 ====================
EXHIBITS = [
    {"id": 1, "name": "静物·柠檬与陶罐", "category": "古典罩染", "tool": "Photoshop 厚涂笔刷",
     "author": "陈嘉禾", "img": "images/01.jpg",
     "desc": "用罩染层层压暗，让柠檬皮的高光与陶罐的哑光在同一束侧光里对峙。"},
    {"id": 2, "name": "侧光肖像", "category": "古典罩染", "tool": "Procreate",
     "author": "林知远", "img": "images/02.jpg",
     "desc": "十几层透明色叠加，测试皮肤在单侧光源下的透气感。"},
    {"id": 3, "name": "河岸午后", "category": "印象派笔触", "tool": "Rebelle 5",
     "author": "周砚清", "img": "images/03.jpg",
     "desc": "不调匀颜色，让碎笔与并置色点在水面自己跳光。"},
    {"id": 4, "name": "麦田的风", "category": "印象派笔触", "tool": "PS 湿边笔刷",
     "author": "许一禾", "img": "images/04.jpg",
     "desc": "风没有形状，于是把笔触方向全部压成一个方向。"},
    {"id": 5, "name": "山脊线", "category": "厚涂肌理", "tool": "3ds Max 渲染 + PS 叠加",
     "author": "苏晓宁", "img": "images/05.jpg",
     "desc": "用厚涂笔触模拟油彩堆叠的物理高度，山因此有了体积。"},
    {"id": 6, "name": "城市褶皱", "category": "厚涂肌理", "tool": "PS 混合器画笔",
     "author": "沈书言", "img": "images/06.jpg",
     "desc": "把建筑结构压成颜料的褶皱，硬边全部揉软。"},
]

# 数组顺序即观看顺序：先罩染，再印象派，最后厚涂
CATEGORIES = ["古典罩染", "印象派笔触", "厚涂肌理"]
CAT_COLORS = ["#A9714B", "#2E3A59", "#8C7B6B"]
CURATOR_NOTE = "六件作品，三种笔触。从古典罩染到印象派碎笔再到厚涂肌理，看颜料如何在屏幕上保持湿润。"

# ==================== 2. 逻辑段 ====================
def filter_exhibits(selected_categories, keyword):
    """多选筛选 + 关键词搜索：都不填则展示全部"""
    result = []
    for item in EXHIBITS:
        if len(selected_categories) > 0 and item["category"] not in selected_categories:
            continue
        if keyword.strip() != "" and keyword.strip() not in item["name"]:
            continue
        result.append(item)
    return result


def count_by_category(items):
    """统计每类数量，三个类别固定出现（没有作品也计 0 件）"""
    counts = {}
    for category in CATEGORIES:
        counts[category] = 0
    for item in items:
        counts[item["category"]] += 1
    return counts


def find_by_id(item_id):
    """按 id 找作品，找不到返回 None"""
    for item in EXHIBITS:
        if item["id"] == item_id:
            return item
    return None


def bar_chart_html(counts):
    """柱状图：纯 HTML，不依赖任何图表库"""
    max_count = 0
    for num in counts.values():
        if num > max_count:
            max_count = num
    columns = ""
    labels = ""
    for name, num in counts.items():
        height = int(num / max_count * 140) if max_count > 0 else 0
        columns += (
            '<div class="chart-col">'
            f'<div class="chart-num">{num} 件</div>'
            f'<div class="chart-bar" style="height:{height}px"></div>'
            "</div>"
        )
        labels += f"<div>{name}</div>"
    return f'<div class="chart-row">{columns}</div><div class="chart-labels">{labels}</div>'


def donut_chart_html(counts):
    """环形占比图：纯 SVG 画圆环，不依赖任何图表库"""
    total = 0
    for num in counts.values():
        total += num
    if total == 0:
        return '<p style="color:#6B5A4C">当前没有作品，暂无占比。</p>'

    radius, width = 62, 26
    circumference = 2 * 3.1415926 * radius
    offset = 0.0
    parts = []
    legend = []
    index = 0
    for name, num in counts.items():
        ratio = num / total
        length = circumference * ratio
        color = CAT_COLORS[index % len(CAT_COLORS)]
        if num > 0:
            parts.append(
                f'<circle cx="110" cy="110" r="{radius}" fill="none" stroke="{color}" '
                f'stroke-width="{width}" stroke-dasharray="{length:.2f} {circumference - length:.2f}" '
                f'stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 110 110)" />'
            )
        offset += length
        legend.append(
            f'<span class="legend-item"><span class="dot" style="background:{color}"></span>'
            f'{name} {num} 件 · {ratio:.0%}</span>'
        )
        index += 1

    svg = (
        '<svg viewBox="0 0 220 220" width="230" height="230">'
        + "".join(parts)
        + f'<text x="110" y="104" text-anchor="middle" font-size="30" fill="#4A3B32">{total}</text>'
        + '<text x="110" y="128" text-anchor="middle" font-size="13" fill="#6B5A4C">件</text>'
        + "</svg>"
    )
    return svg + '<div class="legend">' + "".join(legend) + "</div>"


# ==================== 3. 界面段 ====================
if "selected_id" not in st.session_state:
    st.session_state.selected_id = None

# ---------- 序厅：封面 + 策展导言 ----------
st.markdown('<p class="kicker">序厅 · PROLOGUE</p>', unsafe_allow_html=True)
st.title("颜料未干")
st.caption(CURATOR_NOTE)
st.divider()

detail = find_by_id(st.session_state.selected_id)

if detail is not None:
    # ---------- 作品详情：与卡片墙互斥显示 ----------
    st.markdown('<p class="kicker">展区 · 作品详情</p>', unsafe_allow_html=True)
    left, right = st.columns([2, 3])
    with left:
        st.image(detail["img"], width="stretch")
    with right:
        st.subheader(detail["name"])
        st.write(f"**笔法**：{detail['category']}")
        st.write(f"**创作工具**：{detail['tool']}")
        st.write(f"**作者**：{detail['author']}")
        st.write(detail["desc"])
        if st.button("← 关闭，返回展厅"):
            st.session_state.selected_id = None
            st.rerun()
else:
    # ---------- 展区：多选筛选 + 关键词搜索 ----------
    st.markdown('<p class="kicker">展区 · GALLERY</p>', unsafe_allow_html=True)

    f1, f2 = st.columns([3, 2])
    with f1:
        picked = st.multiselect("按笔法筛选（可多选，不选即全部）", CATEGORIES, default=[],
                         placeholder="全部（不选即展示全部）")
    with f2:
        keyword = st.text_input("关键词搜索", placeholder="输入作品名，如 麦田")

    shown = filter_exhibits(picked, keyword)
    st.caption(f"当前展示 {len(shown)} 件 / 共 {len(EXHIBITS)} 件")

    if len(shown) == 0:
        st.info("没有匹配的作品。清空关键词或换一个笔法再试。")
    else:
        cols = st.columns(3)
        for index, item in enumerate(shown):
            with cols[index % 3]:
                st.image(item["img"], width="stretch")
                st.markdown(f"**{item['name']}**")
                st.caption(item["category"])
                if st.button("查看详情", key=f"detail_{item['id']}"):
                    st.session_state.selected_id = item["id"]
                    st.rerun()

    # ---------- 数据面板：柱状图 + 环形占比图（纯 HTML/SVG）----------
    st.divider()
    st.markdown('<p class="kicker">数据面板 · DATA</p>', unsafe_allow_html=True)

    counts_now = count_by_category(shown)

    m1, m2, m3 = st.columns(3)
    m1.metric("展厅展品总数", len(EXHIBITS))
    m2.metric("当前展示件数", len(shown))
    m3.metric("笔法类别数", len(CATEGORIES))

    chart_left, chart_right = st.columns(2)
    with chart_left:
        st.markdown("**各类笔法展品数量（柱状图）**")
        st.markdown(bar_chart_html(counts_now), unsafe_allow_html=True)
    with chart_right:
        st.markdown("**当前展示的类别占比（环形图）**")
        st.markdown(donut_chart_html(counts_now), unsafe_allow_html=True)

    # ---------- 结语 ----------
    st.divider()
    st.markdown('<p class="kicker">结语 · EPILOGUE</p>', unsafe_allow_html=True)
    st.write("油画最迷人的一刻，不是画完，而是等它干。六件作品按笔法排成一条观看路径，从透明的暗部一路走到堆叠的厚度。")
    st.caption("《程序设计基础（Python）》AI 辅助开发实训作品 · 数字媒体技术")
