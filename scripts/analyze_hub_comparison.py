import pandas as pd
import numpy as np
from scipy import stats

# ============================================================
# 配置 - 请修改为您的实际路径
# ============================================================
A1_S0_PATH = "data/A1_S0_30runs.csv"
A1_SCF_PATH = (
    "data/A1_SCFRSim_30runs2.csv"  # 请确认
)
HUB_S0_PATH = "data/A1_Hub_S0_30runs.csv"
HUB_SCF_PATH = (
    "data/A1_Hub_SCFRSim_30runs.csv"
)

DISRUPTION_DAY = 10
SIM_END = 100
RECOVERY_THRESHOLD = 0.95
N_RUNS = 30


# ============================================================
# 核心计算函数
# ============================================================
def trapz(y, x):
    if hasattr(np, "trapezoid"):
        return np.trapezoid(y, x)
    else:
        return np.trapz(y, x)


def calc_metrics(run_data):
    net = run_data.groupby("time")["orderFulfillmentRate"].mean().reset_index()
    t = net["time"].values
    perf = net["orderFulfillmentRate"].values

    # 基线 (0~9天平均)
    baseline = perf[(t >= 0) & (t <= 9)].mean()
    target = baseline * RECOVERY_THRESHOLD

    # 恢复时间
    rec_time = SIM_END
    for i in range(len(t)):
        if t[i] >= DISRUPTION_DAY and perf[i] >= target:
            if i > 0 and perf[i - 1] < target:
                slope = (perf[i] - perf[i - 1]) / (t[i] - t[i - 1])
                rec_time = (
                    t[i - 1] + (target - perf[i - 1]) / slope if slope > 0 else t[i]
                )
            else:
                rec_time = t[i]
            break
    rec_duration = rec_time - DISRUPTION_DAY

    # 韧性损失
    mask = (t >= DISRUPTION_DAY) & (t <= rec_time)
    t_sub = t[mask].copy()
    perf_sub = perf[mask].copy()
    if rec_time not in t_sub:
        t_sub = np.append(t_sub, rec_time)
        perf_sub = np.append(perf_sub, target)
    loss = trapz(baseline - perf_sub, t_sub)
    loss = max(0, loss)

    return loss, rec_duration


def analyze_scenario(path, name):
    df = pd.read_csv(path)
    results = []
    for rid in range(1, N_RUNS + 1):
        run = df[df["runId"] == rid]
        loss, rec = calc_metrics(run)
        results.append([rid, loss, rec])
    res = pd.DataFrame(results, columns=["runId", "loss", "recovery"])
    return res


# ============================================================
# 执行分析
# ============================================================
print("=" * 70)
print("A1 物理中断对比分析：普通制造商 vs 度数最高节点")
print("=" * 70)

scenarios = {
    "A1+S0 (普通节点)": analyze_scenario(A1_S0_PATH, "A1+S0"),
    "A1+SCF-RSim (普通节点)": analyze_scenario(A1_SCF_PATH, "A1+SCF"),
    "A1_Hub+S0 (Hub节点)": analyze_scenario(HUB_S0_PATH, "Hub+S0"),
    "A1_Hub+SCF-RSim (Hub节点)": analyze_scenario(HUB_SCF_PATH, "Hub+SCF"),
}

# ============================================================
# 输出统计结果
# ============================================================
print("\n[1] 统计摘要")
print("-" * 70)
results_table = []
for name, df in scenarios.items():
    loss_mean = df["loss"].mean()
    loss_std = df["loss"].std()
    rec_mean = df["recovery"].mean()
    rec_std = df["recovery"].std()
    results_table.append([name, loss_mean, loss_std, rec_mean, rec_std])
    print(f"{name}:")
    print(f"  韧性损失: {loss_mean:.4f} ± {loss_std:.4f}")
    print(f"  恢复时间: {rec_mean:.1f} ± {rec_std:.1f} 天")

# ============================================================
# 论文用表格
# ============================================================
print("\n[2] 论文表格（可直接使用）")
print("-" * 70)
print("| Scenario | Resilience Loss (Mean ± Std) | Recovery Time (Mean ± Std) |")
print("|----------|------------------------------|----------------------------|")
for row in results_table:
    print(f"| {row[0]} | {row[1]:.4f} ± {row[2]:.4f} | {row[3]:.1f} ± {row[4]:.1f} |")

# ============================================================
# 统计检验（Hub S0 vs Hub SCF-RSim）
# ============================================================
print("\n[3] 统计检验：Hub 场景下 S0 vs SCF-RSim")
print("-" * 70)

hub_s0 = scenarios["A1_Hub+S0 (Hub节点)"]
hub_scf = scenarios["A1_Hub+SCF-RSim (Hub节点)"]

loss_s0 = hub_s0["loss"].values
loss_scf = hub_scf["loss"].values

# 如果两组数据都为零，无法进行检验
if loss_s0.std() == 0 and loss_scf.std() == 0:
    print("两组韧性损失均为 0（标准差为 0），统计上无显著差异。")
    print("结论：Hub 节点中断同样被网络完全吸收，策略无额外效果。")
else:
    t_stat, p_val = stats.ttest_rel(loss_s0, loss_scf)
    print(f"配对 t 检验: t={t_stat:.4f}, p={p_val:.4f}")
    if p_val < 0.05:
        print("  ✅ 差异显著")
    else:
        print("  ⚠️ 差异不显著")

# ============================================================
# 结论
# ============================================================
print("\n" + "=" * 70)
print("初步结论")
print("=" * 70)

loss_avg = {
    "A1+S0": scenarios["A1+S0 (普通节点)"]["loss"].mean(),
    "A1_Hub+S0": scenarios["A1_Hub+S0 (Hub节点)"]["loss"].mean(),
}

if loss_avg["A1+S0"] == 0 and loss_avg["A1_Hub+S0"] == 0:
    print("⚠️ 普通节点和 Hub 节点的韧性损失均为 0。")
    print(
        "   这表明：在 BA 网络结构中，单节点中断（无论是普通制造商还是度数最高的 Hub 节点）"
    )
    print("   均被网络冗余完全吸收，不会产生系统级韧性损失。")
    print(
        "   这一结果意味着：若要使物理中断产生可观测的韧性损失，可能需要同时中断多个节点，"
    )
    print("   或中断无法被替代的节点（如唯一制造商）。")
elif loss_avg["A1_Hub+S0"] > 0:
    print("✅ Hub 节点中断产生了韧性损失（>0），表明关键节点确实存在脆弱性。")
    print(
        f"   普通制造商损失 = {loss_avg['A1+S0']:.4f}, Hub 节点损失 = {loss_avg['A1_Hub+S0']:.4f}"
    )
else:
    print("⚠️ 数据结果需进一步确认")
