import pandas as pd
import numpy as np

csv_path = "data/C1_SCFRSim_30runs2.csv"  # 请确认路径
EXPECTED_RUNS = 30
EXPECTED_ROWS_PER_RUN = 100 * 101

df = pd.read_csv(csv_path)
df["isDisrupted"] = df["isDisrupted"].astype(bool)

print("=== 场景4（C1+SCF-RSim）验证 ===")

# 1. 基本完整性
assert len(df) == EXPECTED_RUNS * EXPECTED_ROWS_PER_RUN, (
    f"数据行数应为 {EXPECTED_RUNS * EXPECTED_ROWS_PER_RUN}，实际为 {len(df)}"
)
print(f"✅ 数据行数正确: {len(df)}（含表头共 {1 + len(df)} 行）")

# 2. runId 分布
run_counts = df.groupby("runId").size()
assert len(run_counts) == EXPECTED_RUNS, (
    f"runId 数量应为 {EXPECTED_RUNS}，实际为 {len(run_counts)}"
)
assert (run_counts == EXPECTED_ROWS_PER_RUN).all(), "存在 runId 数据条数异常"
print(f"✅ runId 1~{EXPECTED_RUNS} 齐全，每个 {EXPECTED_ROWS_PER_RUN} 行")

# 3. 策略列检查（关键差异：应为 SCF_RSim）
assert df["strategy"].unique()[0] == "SCF_RSim", (
    f"策略列应为 SCF_RSim，实际为 {df['strategy'].unique()}"
)
print("✅ 策略列为 SCF_RSim")

# 4. 金融传染检查（与场景3相同）
for rid in range(1, EXPECTED_RUNS + 1):
    run = df[df["runId"] == rid]
    shock_period = run[(run["time"] >= 10) & (run["time"] <= 98)]
    assert np.allclose(shock_period["financialShockMultiplier"], 0.6), (
        f"runId {rid} 冲击期间 financialShockMultiplier 不为 0.6"
    )
    recovery = run[(run["time"] == 99) | (run["time"] == 100)]
    assert np.allclose(recovery["financialShockMultiplier"], 1.0), (
        f"runId {rid} 恢复后 financialShockMultiplier 不为 1.0"
    )
print("✅ 所有 runId 金融传染正确触发并恢复")

# 5. 网络整体履行率变化
for rid in range(1, EXPECTED_RUNS + 1):
    run = df[df["runId"] == rid]
    net = run.groupby("time")["orderFulfillmentRate"].mean()
    pre = net.loc[:9].mean()
    during = net.loc[10:98].mean()
    post = net.loc[99:100].mean()
    assert during < pre * 0.95, f"runId {rid} 冲击期间履行率未显著下降"
    assert post > during, f"runId {rid} 恢复后履行率未回升"
print("✅ 所有 runId 网络整体履行率下降后回升")

print("\n🎉 场景4（C1+SCF-RSim）验证通过！")
