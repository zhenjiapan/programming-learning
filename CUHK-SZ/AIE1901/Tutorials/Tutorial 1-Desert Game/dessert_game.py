import csv
import os

# Write generated files beside this script, independent of the launch directory.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

import gurobipy as gp
from fpdf import FPDF
from gurobipy import GRB
import pandas as pd

# === Create Gurobi model ===
model = gp.Model("m")

# ## Parameter

T = 30  ## Finish within 30 days
N = 64  ## we have 64 locations, but we don't need to visit them all
K = 2  ## Only two kinds of resources: food and water
M = 1000  # a large number
L = 1200  # the weight restriction
J = 10000  # we have 10,000 dollars at the beginning
W = [0, 3, 2]  # weight for resource W[1] == water; W[2] == food
P = [0, 5, 10]  # price for resource P[1] == water; P[2] == food

comsumption = [{}, {"晴朗": 5, "高温": 8, "沙暴": 10}, {"晴朗": 7, "高温": 6, "沙暴": 10}]
## comsumption[1] == water; comsumption[2] == food

# t -- day, i -- location, k -- resource
t_i = [(t, i) for t in range(1, T + 1) for i in range(1, N + 1)]  # 1 ~ T, 1 ~ N
t_k = [(t, k) for t in range(1, T + 1) for k in range(1, K + 1)]  # 1 ~ T, 1 ~ K
i_k = [(i, k) for i in range(1, N + 1) for k in range(1, K + 1)]  # 1 ~ N, 1 ~ K
t_0_i = [(t, i) for t in range(0, T + 1) for i in range(1, N + 1)]  # 0 ~ T, 1 ~ N
t_0_k = [(t, k) for t in range(0, T + 1) for k in range(1, K + 1)]  # 0 ~ T, 1 ~ K
t_i_k = [(t, i, k) for t in range(1, T + 1) for i in range(1, N + 1) for k in range(1, K + 1)]
# 1 ~ T, 1 ~ N, 1 ~ K

## k=1: water; k=2: food


# Verified website terrain (displayed region IDs are 1-based).
# Source: https://walterbabyrudin.github.io/AIE1901/Week2/demo.html
# JavaScript mountain indices [26, 29, 37, 54] become [27, 30, 38, 55].
village = {4: [1, 2], 13: [1, 2], 19: [1, 2], 24: [1, 2], 28: [1, 2], 42: [1, 2], 47: [1, 2], 48: [1, 2], 52: [1, 2], 62: [1, 2]}  ## you can purchase the resource at village
mine_pos = {10: 1000, 16: 1000, 46: 1000, 51: 1000, 54: 1000}
end_pos = [64]

mountain_pos = {27, 30, 38, 55}
assert not ((set(village) | set(mine_pos) | {1, 64}) & mountain_pos)


def calculate_adjacent_hexagons():
    adjacent_map = {}
    blocked = {i - 1 for i in mountain_pos}
    for i in range(64):  # 原始编号0-63
        if i in blocked:
            adjacent_map[i] = []
            continue
        row = i // 8
        is_even_row = row % 2 == 0
        adjacent = []

        adjacent.append(i)  # 添加自身索引，保证对角线为1

        # 左右相邻（横向）
        if i % 8 != 0:
            adjacent.append(i - 1)
        if i % 8 != 7:
            adjacent.append(i + 1)

        # 上方相邻
        if row > 0:
            if is_even_row:
                if i % 8 != 0:
                    adjacent.append(i - 9)
                adjacent.append(i - 8)
            else:
                adjacent.append(i - 8)
                if i % 8 != 7:
                    adjacent.append(i - 7)

        # 下方相邻
        if row < 7:
            if is_even_row:
                adjacent.append(i + 8)
                if i % 8 != 0:
                    adjacent.append(i + 7)
            else:
                if i % 8 != 7:
                    adjacent.append(i + 9)
                adjacent.append(i + 8)

        # 排除越界和障碍；仅可通行格子允许原地停留
        adjacent = sorted({x for x in adjacent if 0 <= x < 64 and x not in blocked})
        adjacent_map[i] = adjacent
    return adjacent_map


def generate_adjacency_matrix():
    adjacent_map = calculate_adjacent_hexagons()
    matrix = []

    # 第一行：第一个单元格为空，其余为1-64
    header = [''] + [i + 1 for i in range(64)]
    matrix.append(header)

    # 生成每行数据：第一列为1-64，其余为0或1
    for i in range(64):
        row_data = [0] * 64
        for neighbor in adjacent_map[i]:
            row_data[neighbor] = 1
        matrix_row = [i + 1] + row_data
        matrix.append(matrix_row)

    return matrix


def save_to_csv(matrix, file_path=os.path.join(BASE_DIR, 'adjacency_matrix.csv')):
    with open(file_path, 'w', newline='', encoding='gbk') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerows(matrix)


if __name__ == "__main__":
    adjacency_matrix = generate_adjacency_matrix()
    save_to_csv(adjacency_matrix)

    # Weather data for 30 days
    weather_conditions = [
        '高温', '高温', '晴朗', '沙暴', '晴朗', '高温', '沙暴', '晴朗', '高温', '高温',
        '沙暴', '高温', '晴朗', '高温', '高温', '高温', '沙暴', '沙暴', '高温', '高温',
        '晴朗', '晴朗', '高温', '晴朗', '沙暴', '高温', '晴朗', '晴朗', '高温', '高温'
    ]
    df = pd.DataFrame([weather_conditions], columns=[str(i) for i in range(1, 31)])
    df.to_csv(os.path.join(BASE_DIR, 'weather.csv'), index=False, encoding='utf-8-sig')

weather_data = pd.read_csv(os.path.join(BASE_DIR, 'weather.csv'), encoding='utf-8')
pos_data = pd.read_csv(os.path.join(BASE_DIR, 'adjacency_matrix.csv'), encoding='gbk')

# Special locations are defined above the adjacency builder.

A = {(t, k): comsumption[k][weather_data.loc[0, str(t)]] for t, k in t_k}
# base consumption for resource k on day t
B = {t: weather_data.loc[0, str(t)] == "沙暴" for t in range(1, T + 1)}
# sandstorm weather
D = {(i, k): int(i in village.keys() and k in village[i]) for i, k in i_k}
# binary - whether it is available to buy resource k at location i
E = {i: int(i in mine_pos) for i in range(1, N + 1)}
# binary - whether location i have minery
F = {i: int(i in end_pos) for i in range(1, N + 1)}
# binary - whether location i is the destination
G = {i: mine_pos[i] if i in mine_pos else 0 for i in range(1, N + 1)}
# integer - the mining benefit at location i (=1000 if E[i]==1)
H = {(i, j): int(pos_data.loc[i - 1, str(j)]) for i in range(1, N + 1) for j in range(1, N + 1)}
# binary - whether location i and j are neighbour

# ## Decision Variable

# Binary variable - whether we arrive at location i at day t
x = model.addVars(t_0_i, vtype=GRB.BINARY, name="x")

# Binary variable - whether the player stay at location i at day t
y = model.addVars(t_i, vtype=GRB.BINARY, name="y")

# Integer purchase after the day-t action; t=0 buys before the first action
z = model.addVars(t_0_k, vtype=GRB.INTEGER, name="z", lb=0)

# Binary variable - whether the player dig mine at day t
w = model.addVars(range(1, T + 1), vtype=GRB.BINARY, name="w")

# Binary variable - whether arrive at location with resource k at day t
a = model.addVars(t_0_k, vtype=GRB.BINARY, name="a")
model.addConstrs(
    (a[t, k] == gp.quicksum(x[t, i] * D[i, k] for i in range(1, N + 1)) for t, k in t_0_k),
    name="a_def",
)

# Binary variable - whether available to dig minery
b = model.addVars(range(1, T + 1), vtype=GRB.BINARY, name="b")
model.addConstrs(
    (b[t] == gp.quicksum(y[t, i] * E[i] for i in range(1, N + 1)) for t in range(1, T + 1)),
    name="b_def",
)

# Binary variable - whether the player arrived at destination
d = model.addVars(range(0, T + 1), vtype=GRB.BINARY, name="d")
model.addConstrs(
    (d[t] == gp.quicksum(x[t, i] * F[i] for i in range(1, N + 1)) for t in range(0, T + 1)),
    name="d_def",
)

# Integer inventory after the day-t action, BEFORE buying at the arrival region
u = model.addVars(t_0_k, vtype=GRB.INTEGER, name="u", lb=0)

# Integer inventory AFTER buying at the arrival region, carried into day t+1
v = model.addVars(t_0_k, vtype=GRB.INTEGER, name="v", lb=0)

# Continuous variable - the left fund at day t
s = model.addVars(range(0, T + 1), vtype=GRB.INTEGER, name="s")

# ## Constraints

# (1) Starting point
model.addConstr(x[0, 1] == 1, "start")
model.addConstrs(
    (x[t, i] == 0 for t in range(T + 1) for i in mountain_pos),
    name="blocked_region",
)

# (2) Must get back to destination before Day 30
model.addConstr(x[T, N] == 1, "end")

# (3) Must present at one location every day
model.addConstrs(
    (gp.quicksum(x[t, i] for i in range(1, N + 1)) == 1 for t in range(0, T + 1)),
    name="one_location",
)

# (4) Can only visit adjacent regions
model.addConstrs(
    (x[t, i] + x[t - 1, j] <= H[i, j] + 1 for t, i in t_i for j in range(1, N + 1)),
    name="adjacent",
)

# (5) Weight limitation
model.addConstrs(
    (gp.quicksum(v[t, k] * W[k] for k in range(1, K + 1)) <= L for t in range(0, T + 1)),
    name="weight",
)

# (6) Stay at original place when sandstorm
model.addConstrs(
    (gp.quicksum(y[t, i] for i in range(1, N + 1)) == 1 for t in range(1, T + 1) if B[t]),
    name="sandstorm_stop",
)

# (7) Dig mine
model.addConstrs((w[t] <= b[t] for t in range(1, T + 1)), name="mine")

# (8) Resource Purchase
model.addConstrs(
    (z[t, k] <= a[t, k] * M for t in range(1, T + 1) for k in range(1, K + 1)),
    name="purchase",
)

# (9) No return after arrive at destination
model.addConstrs((d[t] <= d[t + 1] for t in range(0, T)), name="no_return")

# (10) Stay and moving constraints
model.addConstrs((y[t, i] <= x[t, i] for t, i in t_i), name="stay1")
model.addConstrs((y[t, i] <= x[t - 1, i] for t, i in t_i), name="stay2")
model.addConstrs(
    (x[t - 1, i] + x[t, i] <= y[t, i] + 1 for t, i in t_i),
    name="stay3",
)

# 状态转移方程
# (1) 剩余资源状态转移
model.addConstrs(
    (
        u[t, k]
        == v[t - 1, k]
        - (2 * w[t] - gp.quicksum(y[t, i] for i in range(1, N + 1)) + 2 - d[t - 1]) * A[t, k]
        for t in range(1, T + 1)
        for k in range(1, K + 1)
    ),
    name="resource_transition",
)
model.addConstrs(
    (v[t, k] == u[t, k] + z[t, k] for t, k in t_0_k),
    name="resource_balance",
)

# (2) 初始资源为0
model.addConstrs((u[0, k] == 0 for k in range(1, K + 1)), name="initial_resource")

# (3) 初始资金购买资源
model.addConstr(
    s[0] == J - gp.quicksum(z[0, k] * P[k] for k in range(1, K + 1)),
    name="initial_fund",
)

# (4) 资金转移方程
model.addConstrs(
    (
        s[t]
        == s[t - 1]
        + 1000 * w[t]
        - 2 * gp.quicksum(z[t, k] * P[k] for k in range(1, K + 1))
        for t in range(1, T + 1)
    ),
    name="fund_transition",
)

# ## Objective Function

# Exact website settlement: Math.round(2.5 * water) + 5 * food.
# Inventories are whole boxes. These inequalities encode rounding half up.
water_refund = model.addVars([0], vtype=GRB.INTEGER, lb=0, name="water_refund")[0]
model.addConstr(2 * water_refund >= 5 * v[T, 1], name="refund_lower")
model.addConstr(2 * water_refund <= 5 * v[T, 1] + 1, name="refund_upper")
model.setObjective(s[T] + water_refund + 5 * v[T, 2], GRB.MAXIMIZE)

# ## Optimal Solution

model.optimize()

RESOURCE_NAMES = {1: "水", 2: "食物"}
RESOURCE_NAMES_EN = {1: "water", 2: "food"}
WEATHER_EN = {"晴朗": "Sunny", "高温": "Hot", "沙暴": "Sandstorm"}
LOCATION_TAG_EN = {"村庄": "Village", "矿山": "Mine", "终点": "Destination"}


def _val(var, tol=1e-5):
    """Round Gurobi solution values to integers for display."""
    if abs(var.X - round(var.X)) < tol:
        return int(round(var.X))
    return var.X


def _location_tag(loc, lang="zh"):
    tags = []
    if loc in village:
        tags.append("村庄")
    if loc in mine_pos:
        tags.append("矿山")
    if loc in end_pos:
        tags.append("终点")
    if lang == "en":
        tag_text = "/".join(LOCATION_TAG_EN[t] for t in tags)
        return f"Region {loc}" + (f" ({tag_text})" if tag_text else "")
    return f"区域 {loc}" + (f"（{'/'.join(tags)}）" if tags else "")


def _describe_action(day, prev_loc, curr_loc, mine, stayed, sandstorm, lang="zh"):
    if mine > 0:
        if prev_loc != curr_loc:
            raise ValueError("Cannot move and mine on the same day.")
        if lang == "en":
            storm_note = "Mine in place on sandstorm day" if sandstorm else "Mine in place"
            return (
                f"{storm_note} (at {_location_tag(prev_loc, lang)}, "
                f"consumption = 3× base rate)"
            )
        storm_note = "沙暴日原地挖矿" if sandstorm else "原地挖矿"
        return f"{storm_note}（在{_location_tag(prev_loc, lang)}，消耗基础量的 3 倍）"
    if sandstorm:
        if prev_loc != curr_loc:
            raise ValueError("Cannot move on a sandstorm day.")
        if lang == "en":
            return "Stay in place on sandstorm day (consumption = 1× base rate)"
        return "沙暴日原地停留（消耗基础量的 1 倍）"
    if prev_loc == curr_loc:
        if lang == "en":
            return f"Stay in place ({_location_tag(curr_loc, lang)})"
        return f"原地停留（{_location_tag(curr_loc, lang)}）"
    if lang == "en":
        return f"Move {_location_tag(prev_loc, lang)} → {_location_tag(curr_loc, lang)}"
    return f"移动 {_location_tag(prev_loc, lang)} → {_location_tag(curr_loc, lang)}"


def _purchase_lines(day, z_vars, lang="zh"):
    lines = []
    total_cost = 0
    price_multiplier = 1 if day == 0 else 2
    resource_names = RESOURCE_NAMES_EN if lang == "en" else RESOURCE_NAMES
    for k in range(1, K + 1):
        qty = _val(z_vars[day, k])
        if qty > 0:
            unit_price = P[k] * price_multiplier
            cost = qty * unit_price
            total_cost += cost
            if lang == "en":
                price_note = "base price" if day == 0 else "village 2× price"
                lines.append(
                    f"    Buy {resource_names[k]}: {qty} box(es) × {unit_price} yuan/box "
                    f"= {cost} yuan ({price_note})"
                )
            else:
                price_note = "基准价" if day == 0 else "村庄双倍价"
                lines.append(
                    f"    购买{resource_names[k]}: {qty} 箱 × {unit_price} 元/箱 = {cost} 元（{price_note}）"
                )
    if not lines:
        lines.append("    Purchase: none" if lang == "en" else "    购买: 无")
    elif lang == "en":
        lines.append(f"    Total purchase cost: {total_cost} yuan")
    else:
        lines.append(f"    购买总花费: {total_cost} 元")
    return lines, total_cost


def _find_cjk_font():
    """Pick a system font that supports Chinese characters."""
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def save_replay_log_pdf(lines, pdf_path="game_replay.pdf"):
    """Save replay guide lines to a PDF file."""
    font_path = _find_cjk_font()
    if font_path is None:
        raise FileNotFoundError("未找到可用的中文字体，无法生成 PDF。")

    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(left=15, top=15, right=15)
    pdf.add_page()
    pdf.add_font("CJK", "", font_path)

    line_height = 6
    page_bottom = pdf.h - pdf.b_margin
    text_width = pdf.epw

    def write_line(text, size=10, spacing=0):
        if pdf.get_y() + line_height > page_bottom:
            pdf.add_page()
        pdf.set_font("CJK", size=size)
        if spacing:
            pdf.ln(spacing)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(text_width, line_height, text)

    for line in lines:
        if not line.strip():
            write_line(" ")
            continue
        if set(line.strip()) == {"="}:
            pdf.ln(2)
            y = pdf.get_y()
            pdf.line(pdf.l_margin, y, pdf.l_margin + text_width, y)
            pdf.ln(4)
            continue
        if (
            line.startswith("【第")
            or line.startswith("【复现")
            or line.startswith("【Day")
            or line.startswith("【Replay")
        ):
            write_line(line, size=11, spacing=2)
        elif line.startswith("沙漠穿越") or line.startswith("Desert Crossing"):
            write_line(line, size=13, spacing=2)
        else:
            write_line(line)

    pdf.output(pdf_path)


def build_replay_log_lines(model, x_vars, y_vars, z_vars, w_vars, u_vars, v_vars, s_vars, lang="zh"):
    """Build day-by-day replay guide text lines from the optimal solution."""
    locations = {}
    for (day, loc), var in x_vars.items():
        if _val(var) > 0:
            locations[day] = loc

    arrival_day = next(day for day in range(T + 1) if locations[day] in end_pos)
    terminal_water = int(round(_val(v_vars[T, 1])))
    terminal_food = int(round(_val(v_vars[T, 2])))
    refund = (5 * terminal_water + 1) // 2 + 5 * terminal_food
    lines = []
    lines.append("=" * 60)
    if lang == "en":
        lines.append("Desert Crossing — Optimal Strategy Replay Guide")
        lines.append("=" * 60)
        lines.append(f"Optimal final value (incl. surplus refund): {model.ObjVal:.0f} yuan")
        lines.append(f"Remaining funds at destination: {_val(s_vars[T])} yuan")
        lines.append(f"Surplus resource refund (website rounding): {refund} yuan")
        lines.append("")
        lines.append("【How to Play】")
        lines.append("  - Day 0: buy water/food at the start (Region 1) at base price")
        lines.append("  - Days 1–30: act according to weather, then buy at villages (2× price)")
        lines.append("  - Stay = 1×, move = 2×, mine = 3× base consumption; mining earns 1000 yuan")
        lines.append("  - Cannot move on sandstorm days, but mining is allowed at mines")
        lines.append("  - Villages: " + ", ".join(map(str, sorted(village))))
        lines.append("  - Mines: " + ", ".join(map(str, sorted(mine_pos))))
        lines.append("  - Obstacles: " + ", ".join(map(str, sorted(mountain_pos))))
        lines.append("  - Destination: " + ", ".join(map(str, end_pos)))
        lines.append("  - Website rule: inventory is zero upon arrival at a village; resupply immediately")
        lines.append("  - Stop upon reaching the destination; later model states are not actual actions")
    else:
        lines.append("沙漠穿越 — 最优策略复现指南")
        lines.append("=" * 60)
        lines.append(f"最优终值（含剩余物资折现）: {model.ObjVal:.0f} 元")
        lines.append(f"终点剩余资金: {_val(s_vars[T])} 元")
        lines.append(f"终点剩余物资退款（按网页取整）: {refund} 元")
        lines.append("")
        lines.append("【玩法说明】")
        lines.append("  - 第 0 天：在起点（区域 1）按基准价购买水/食物")
        lines.append("  - 第 1~30 天：每天先根据天气行动，再在村庄可购买（双倍价）")
        lines.append("  - 停留消耗基础量的 1 倍，移动 2 倍，挖矿 3 倍；挖矿收益为 1000 元")
        lines.append("  - 沙暴日不可移动，但在矿山可以选择挖矿")
        lines.append("  - 村庄: " + "、".join(map(str, sorted(village))))
        lines.append("  - 矿山: " + "、".join(map(str, sorted(mine_pos))))
        lines.append("  - 障碍: " + "、".join(map(str, sorted(mountain_pos))))
        lines.append("  - 终点: " + "、".join(map(str, end_pos)))
        lines.append("  - 本模型采用网页规则：到达村庄时物资为零，可以立即补给")
        lines.append("  - 到达终点即停止，之后的模型状态不代表实际行动")
    lines.append("")

    # Day 0 — initial purchase before departure
    lines.append("-" * 60)
    if lang == "en":
        lines.append("【Day 0】Before Departure — Starting Purchase")
        lines.append(f"  Location: {_location_tag(1, lang)}")
        lines.append("  Weather: (before departure; no daily consumption)")
    else:
        lines.append("【第 0 天】出发前 — 起点采购")
        lines.append(f"  位置: {_location_tag(1, lang)}")
        lines.append("  天气: （出发前，无当日天气消耗）")
    purchase_lines, _ = _purchase_lines(0, z_vars, lang)
    lines.extend(purchase_lines)
    water, food = _val(v_vars[0, 1]), _val(v_vars[0, 2])
    weight = water * W[1] + food * W[2]
    if lang == "en":
        lines.append(
            f"  After purchase: water {water} box(es), food {food} box(es) "
            f"(weight {weight}/{L})"
        )
        lines.append(f"  Funds: {J} → {_val(s_vars[0])} yuan")
    else:
        lines.append(f"  采购后物资: 水 {water} 箱, 食物 {food} 箱（负重 {weight}/{L}）")
        lines.append(f"  资金: {J} → {_val(s_vars[0])} 元")
    lines.append("")

    for day in range(1, arrival_day + 1):
        prev_loc = locations[day - 1]
        curr_loc = locations[day]
        weather = weather_data.loc[0, str(day)]
        weather_display = WEATHER_EN.get(weather, weather) if lang == "en" else weather
        sandstorm = B[day]
        mine = _val(w_vars[day])
        stayed = any(_val(y_vars[day, i]) > 0 for i in range(1, N + 1))
        money_before = _val(s_vars[day - 1])
        money_after = _val(s_vars[day])

        water_before = _val(v_vars[day - 1, 1])
        food_before = _val(v_vars[day - 1, 2])
        water_mid = _val(u_vars[day, 1])
        food_mid = _val(u_vars[day, 2])
        water_after = _val(v_vars[day, 1])
        food_after = _val(v_vars[day, 2])

        water_consumed = water_before - water_mid
        food_consumed = food_before - food_mid
        weight_after = water_after * W[1] + food_after * W[2]

        lines.append("-" * 60)
        if lang == "en":
            lines.append(f"【Day {day}】")
            lines.append(f"  Weather: {weather_display}" + (" ⚠ Sandstorm" if sandstorm else ""))
            lines.append(f"  Location at day start: {_location_tag(prev_loc, lang)}")
            lines.append(
                f"  Action: {_describe_action(day, prev_loc, curr_loc, mine, stayed, sandstorm, lang)}"
            )
            lines.append(f"  Location at day end: {_location_tag(curr_loc, lang)}")
            if mine > 0:
                lines.append("  Mining: yes → earned 1000 yuan")
            lines.append(
                f"  Resource consumption: water {water_consumed} box(es), "
                f"food {food_consumed} box(es)"
            )
            lines.append(
                f"    (Base consumption — water {A[day, 1]}/stay-day, "
                f"food {A[day, 2]}/stay-day; stay ×1, move ×2, mine ×3)"
            )
            lines.append(
                f"  After consumption: water {water_mid} box(es), food {food_mid} box(es)"
            )
            purchase_lines, purchase_cost = _purchase_lines(day, z_vars, lang)
            lines.append("  Village purchase:")
            lines.extend(purchase_lines)
            lines.append(
                f"  End-of-day inventory: water {water_after} box(es), "
                f"food {food_after} box(es) (weight {weight_after}/{L})"
            )
            income = 1000 * mine
            net_money = money_after - money_before
            lines.append(
                f"  Funds: {money_before} → {money_after} yuan "
                f"(mining +{income}, purchase -{purchase_cost}, net {net_money:+g})"
            )
        else:
            lines.append(f"【第 {day} 天】")
            lines.append(f"  天气: {weather}" + (" ⚠ 沙暴" if sandstorm else ""))
            lines.append(f"  日初位置: {_location_tag(prev_loc, lang)}")
            lines.append(
                f"  行动: {_describe_action(day, prev_loc, curr_loc, mine, stayed, sandstorm, lang)}"
            )
            lines.append(f"  日末位置: {_location_tag(curr_loc, lang)}")
            if mine > 0:
                lines.append("  挖矿: 是 → 获得 1000 元")
            lines.append(f"  资源消耗: 水 {water_consumed} 箱, 食物 {food_consumed} 箱")
            lines.append(
                f"    （当日基础消耗 — 水 {A[day, 1]}/停留日, 食物 {A[day, 2]}/停留日；"
                f"停留 ×1、移动 ×2、挖矿 ×3）"
            )
            lines.append(f"  消耗后物资: 水 {water_mid} 箱, 食物 {food_mid} 箱")
            purchase_lines, purchase_cost = _purchase_lines(day, z_vars, lang)
            lines.append("  村庄采购:")
            lines.extend(purchase_lines)
            lines.append(
                f"  日末物资: 水 {water_after} 箱, 食物 {food_after} 箱（负重 {weight_after}/{L}）"
            )
            income = 1000 * mine
            net_money = money_after - money_before
            lines.append(
                f"  资金: {money_before} → {money_after} 元"
                f"（挖矿 +{income}，采购 -{purchase_cost}，净变化 {net_money:+g}）"
            )
        lines.append("")

    lines.append("=" * 60)
    if lang == "en":
        lines.append("【Replay Checklist】")
        lines.append(
            f"  ✓ Arrived after Day {arrival_day} action: "
            f"{_location_tag(locations[arrival_day], lang)}"
        )
        lines.append(f"  ✓ Funds at destination: {_val(s_vars[T])} yuan")
        lines.append(
            f"  ✓ Surplus at destination: water {_val(v_vars[T, 1])} box(es), "
            f"food {_val(v_vars[T, 2])} box(es)"
        )
    else:
        lines.append("【复现检查清单】")
        lines.append(f"  ✓ 第 {arrival_day} 天行动后到达: {_location_tag(locations[arrival_day], lang)}")
        lines.append(f"  ✓ 终点资金: {_val(s_vars[T])} 元")
        lines.append(f"  ✓ 终点剩余: 水 {_val(v_vars[T, 1])} 箱, 食物 {_val(v_vars[T, 2])} 箱")
    lines.append("=" * 60)
    return lines


def output_game_replay_log(
    model,
    x_vars,
    y_vars,
    z_vars,
    w_vars,
    u_vars,
    v_vars,
    s_vars,
    log_path=os.path.join(BASE_DIR, "game_replay.log"),
    pdf_path=os.path.join(BASE_DIR, "game_replay.pdf"),
):
    """Print and save a day-by-day replay guide for manually playing the game."""
    if model.Status != GRB.OPTIMAL:
        print("未找到最优解，无法生成游戏复现日志。")
        return

    lines_zh = build_replay_log_lines(model, x_vars, y_vars, z_vars, w_vars, u_vars, v_vars, s_vars, lang="zh")
    lines_en = build_replay_log_lines(model, x_vars, y_vars, z_vars, w_vars, u_vars, v_vars, s_vars, lang="en")
    separator = ["", "=" * 60, "English Version / 英文版本", "=" * 60, ""]
    combined_lines = lines_zh + separator + lines_en
    log_text = "\n".join(combined_lines)
    print(log_text)

    with open(log_path, "w", encoding="utf-8") as f:
        f.write(log_text)
    print(f"\n文本日志已保存至: {log_path}")

    try:
        save_replay_log_pdf(combined_lines, pdf_path)
        print(f"PDF 攻略已保存至: {pdf_path}")
    except Exception as exc:
        print(f"PDF 生成失败: {exc}")


if model.Status == GRB.OPTIMAL:
    print(f"The Maximum capital when arrived at destination: {model.ObjVal}")
    print(f"Solving Time: {model.Runtime:.4f} seconds")
    output_game_replay_log(model, x, y, z, w, u, v, s)
