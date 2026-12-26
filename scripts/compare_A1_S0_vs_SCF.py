import pandas as pd
import numpy as np
from scipy import stats

# ============================================================
# 配置
# ============================================================
A1_S0_PATH = "data/A1_S0_30runs.csv"
A1_SCF_PATH = "data/A1_SCFRSim_30runs2.csv"  # 请确认路径

DISRUPTION_DAY = 10
SIM_END = 100
RECOVERY_THRESHOLD = 0.95
N_RUNS = 30


# ============================================================
# 梯形积分函数
# ============================================================
def trapz(y, x):
    if hasattr(np, "trapezoid"):
        return np.trapezoid(y, x)
    else:
        return np.trapz(y, x)


# ============================================================
# 计算单个run的韧性指标
# ============================================================
def calc_metrics(run_data):
    net = run_data.groupby("time")["orderFulfillmentRate"].mean().reset_index()
    t = net["time"].values
    perf = net["orderFulfillmentRate"].values

    # 基线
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


# ============================================================
# 主分析
# ============================================================
print("=" * 60)
print("A1+S0 vs A1+SCF-RSim 韧性指标对比")
print("=" * 60)

# 读取数据
df_s0 = pd.read_csv(A1_S0_PATH)
df_scf = pd.read_csv(A1_SCF_PATH)

# 计算每个场景的指标
results_s0 = []
for rid in range(1, N_RUNS + 1):
    run = df_s0[df_s0["runId"] == rid]
    loss, rec = calc_metrics(run)
    results_s0.append([rid, loss, rec])
df_s0_metrics = pd.DataFrame(results_s0, columns=["runId", "loss", "recovery"])

results_scf = []
for rid in range(1, N_RUNS + 1):
    run = df_scf[df_scf["runId"] == rid]
    loss, rec = calc_metrics(run)
    results_scf.append([rid, loss, rec])
df_scf_metrics = pd.DataFrame(results_scf, columns=["runId", "loss", "recovery"])

# ============================================================
# 统计输出
# ============================================================
print("\n[1] 统计摘要")
print("-" * 40)
print(f"A1+S0:")
print(
    f"  韧性损失: mean={df_s0_metrics['loss'].mean():.4f}, std={df_s0_metrics['loss'].std():.4f}"
)
print(
    f"  恢复时间: mean={df_s0_metrics['recovery'].mean():.1f}, std={df_s0_metrics['recovery'].std():.1f}"
)

print(f"\nA1+SCF-RSim:")
print(
    f"  韧性损失: mean={df_scf_metrics['loss'].mean():.4f}, std={df_scf_metrics['loss'].std():.4f}"
)
print(
    f"  恢复时间: mean={df_scf_metrics['recovery'].mean():.1f}, std={df_scf_metrics['recovery'].std():.1f}"
)

# ============================================================
# 配对比较 (Welch t-test)
# ============================================================
print("\n[2] 统计检验")
print("-" * 40)

# 配对比较
t_stat, p_val = stats.ttest_rel(df_s0_metrics["loss"], df_scf_metrics["loss"])
print(f"韧性损失配对 t 检验: t={t_stat:.4f}, p={p_val:.4f}")

if p_val < 0.05:
    print("  ✅ 差异显著 (p < 0.05)")
else:
    print("  ⚠️ 差异不显著 (p >= 0.05)")

# 效应量 Cohen's d
diff = df_s0_metrics["loss"] - df_scf_metrics["loss"]
d = diff.mean() / diff.std() if diff.std() > 0 else 0
print(f"Cohen's d = {d:.4f}")

# ============================================================
# 汇总表格（论文用）
# ============================================================
print("\n[3] 论文表格（可直接使用）")
print("-" * 40)

loss_s0_mean = df_s0_metrics["loss"].mean()
loss_s0_std = df_s0_metrics["loss"].std()
loss_scf_mean = df_scf_metrics["loss"].mean()
loss_scf_std = df_scf_metrics["loss"].std()

rec_s0_mean = df_s0_metrics["recovery"].mean()
rec_s0_std = df_s0_metrics["recovery"].std()
rec_scf_mean = df_scf_metrics["recovery"].mean()
rec_scf_std = df_scf_metrics["recovery"].std()

print("| Scenario | Resilience Loss (Mean ± Std) | Recovery Time (Mean ± Std) |")
print("|----------|------------------------------|----------------------------|")
print(
    f"| A1+S0    | {loss_s0_mean:.3f} ± {loss_s0_std:.3f} | {rec_s0_mean:.1f} ± {rec_s0_std:.1f} |"
)
print(
    f"| A1+SCF-RSim | {loss_scf_mean:.3f} ± {loss_scf_std:.3f} | {rec_scf_mean:.1f} ± {rec_scf_std:.1f} |"
)

# ============================================================
# 单次验证结果对比（用于论文说明）
# ============================================================
print("\n[4] 单次验证 vs 30次统计对比")
print("-" * 40)
print(f"A1+S0 单次验证（seed=1）: 损失=0.000, 恢复=0天")
print(f"A1+S0 30次统计: 损失={loss_s0_mean:.3f} ± {loss_s0_std:.3f}")
print(f"A1+SCF-RSim 30次统计: 损失={loss_scf_mean:.3f} ± {loss_scf_std:.3f}")

# ============================================================
# 结论
# ============================================================
print("\n" + "=" * 60)
print("初步结论")
print("=" * 60)

if loss_s0_mean == 0 and loss_scf_mean == 0:
    print("⚠️ A1场景下两种策略的韧性损失均为0（被网络冗余吸收）")
    print("   建议：检查论文中对物理中断的叙述是否合理")
    print("   可能原因：单一制造商中断被100节点BA网络完全吸收")
else:
    print("✅ 两组数据存在差异，可用于论文对比分析")
