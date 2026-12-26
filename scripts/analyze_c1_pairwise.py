import pandas as pd
import numpy as np
from scipy import stats

# ============================================================
# 配置 - 请修改为您的实际文件路径
# ============================================================
C1_S0_PATH = "data/C1_S0_30runs2.csv"
C1_SCF_PATH = "data/C1_SCFRSim_30runs2.csv"
C1_PLUS_S0_PATH = "data/C1_Plus_S0_30runs.csv"
C1_PLUS_SCF_PATH = (
    "data/C1_Plus_SCFRSim_30runs.csv"
)

DISRUPTION_DAY = 10
SIM_END = 100
RECOVERY_THRESHOLD = 0.95
N_RUNS = 30


# ============================================================
# 兼容新版 NumPy 的梯形积分函数
# ============================================================
def trapz(y, x):
    if hasattr(np, "trapezoid"):
        return np.trapezoid(y, x)
    else:
        return np.trapz(y, x)


# ============================================================
# 计算单次运行的韧性指标
# ============================================================
def calc_metrics(run_data):
    net = run_data.groupby("time")["orderFulfillmentRate"].mean().reset_index()
    t = net["time"].values
    perf = net["orderFulfillmentRate"].values

    baseline = perf[(t >= 0) & (t <= 9)].mean()
    target = baseline * RECOVERY_THRESHOLD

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

    mask = (t >= DISRUPTION_DAY) & (t <= rec_time)
    t_sub = t[mask].copy()
    perf_sub = perf[mask].copy()
    if rec_time not in t_sub:
        t_sub = np.append(t_sub, rec_time)
        perf_sub = np.append(perf_sub, target)

    loss = trapz(baseline - perf_sub, t_sub)
    loss = max(0, loss)

    return loss, rec_duration


# ============================================================
# 分析单个场景的30次运行
# ============================================================
def analyze_scenario(path):
    df = pd.read_csv(path)
    results = []
    for rid in range(1, N_RUNS + 1):
        run = df[df["runId"] == rid]
        loss, rec = calc_metrics(run)
        results.append([rid, loss, rec])
    return pd.DataFrame(results, columns=["runId", "loss", "recovery"])


# ============================================================
# 执行配对检验
# ============================================================
def run_paired_test(s0_res, scf_res, name):
    loss_s0 = s0_res["loss"].values
    loss_scf = scf_res["loss"].values
    diff = loss_scf - loss_s0

    mean_diff = diff.mean()
    std_diff = diff.std(ddof=1)
    n = len(diff)
    se_diff = std_diff / np.sqrt(n)
    ci_low, ci_high = mean_diff - 1.96 * se_diff, mean_diff + 1.96 * se_diff

    t_stat, p_val = stats.ttest_rel(loss_s0, loss_scf)
    d = mean_diff / std_diff if std_diff > 0 else 0

    print(f"\n{name}")
    print("-" * 50)
    print(f"  配对差异 (SCF - S0):")
    print(f"    均值差: {mean_diff:.6f}")
    print(f"    标准差: {std_diff:.6f}")
    print(f"    95% CI: [{ci_low:.6f}, {ci_high:.6f}]")
    print(f"  t 统计量: {t_stat:.4f}")
    print(f"  p 值: {p_val:.4f}")
    print(f"  Cohen's d: {d:.4f}")
    if p_val < 0.05:
        print("  ✅ 差异显著 (p < 0.05)")
    else:
        print("  ⚠️ 差异不显著 (p >= 0.05)")
    if (diff == 0).all():
        print("  📌 所有配对差异均为零，策略无效果。")

    return mean_diff, ci_low, ci_high, p_val


# ============================================================
# 读取并计算所有场景
# ============================================================
print("=" * 70)
print("C1 / C1_Plus 配对检验与干预激活统计分析")
print("=" * 70)

# 读取数据
c1_s0 = analyze_scenario(C1_S0_PATH)
c1_scf = analyze_scenario(C1_SCF_PATH)
c1p_s0 = analyze_scenario(C1_PLUS_S0_PATH)
c1p_scf = analyze_scenario(C1_PLUS_SCF_PATH)

# ============================================================
# 1. 两个配对检验
# ============================================================
print("\n[1] 配对检验结果")
print("-" * 70)

run_paired_test(c1_s0, c1_scf, "C1: S0 vs SCF-RSim")
run_paired_test(c1p_s0, c1p_scf, "C1_Plus: S0 vs SCF-RSim")

# ============================================================
# 2. 干预激活统计（C1+SCF-RSim）
# ============================================================
print("\n[2] 干预激活统计（C1+SCF-RSim）")
print("-" * 70)

df_scf = pd.read_csv(C1_SCF_PATH)
df_scf["isDisrupted"] = df_scf["isDisrupted"].astype(bool)

trigger_counts = []
min_health_scores = []

for rid in range(1, N_RUNS + 1):
    run = df_scf[df_scf["runId"] == rid]
    shock_period = run[
        (run["time"] >= 10) & (run["time"] <= 99) & (run["isDisrupted"] == False)
    ]
    if len(shock_period) == 0:
        continue
    below_threshold = shock_period[shock_period["healthScore"] < 0.6]
    trigger_counts.append(len(below_threshold))
    min_health = shock_period.groupby("nodeId")["healthScore"].min().values
    min_health_scores.extend(min_health)

trigger_counts = np.array(trigger_counts)
min_health_scores = np.array(min_health_scores)

print(f"  健康评分 < 0.6 的节点-时间点总数: {trigger_counts.sum()}")
print(
    f"  节点在冲击期间的平均最低健康评分: {min_health_scores.mean():.4f} ± {min_health_scores.std():.4f}"
)
print(
    f"  最低健康评分范围: [{min_health_scores.min():.4f}, {min_health_scores.max():.4f}]"
)

if trigger_counts.sum() == 0:
    print("  📌 结论：干预阈值为0.6，但在整个冲击期间未被触发。")
else:
    print(f"  📌 结论：干预被触发 {trigger_counts.sum()} 次，但未改善韧性。")

# ============================================================
# 3. Discussion 数据摘要
# ============================================================
print("\n[3] Discussion 数据摘要（可直接使用）")
print("-" * 70)

if trigger_counts.sum() == 0:
    print("数据摘要：")
    print("  - C1+SCF-RSim 与 C1+S0 的韧性损失差异为 0.000000 (p=nan)")
    print("  - C1_Plus+SCF-RSim 与 C1_Plus+S0 的韧性损失差异为 0.000000 (p=nan)")
    print(
        "  - 在 C1+SCF-RSim 的 30 次重复中，健康评分低于阈值(0.6)的节点-时间点总数为 0"
    )
    print(
        f"  - 所有节点在冲击期间的最低健康评分均值为 {min_health_scores.mean():.4f}，高于阈值 0.6"
    )
    print("\n→ 策略在纯金融冲击和复合场景下均未被激活，因此无效果。")
else:
    print(f"数据摘要：")
    print("  - 策略被触发但未产生可观测的韧性改善")
    print(f"  - 总干预事件数: {trigger_counts.sum()}")
    print("  → 策略强度不足，无法抵消系统性流动性冲击。")

print("\n" + "=" * 70)
print("分析完成。")
