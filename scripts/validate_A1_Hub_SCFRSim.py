import pandas as pd

csv_path = (
    "data/A1_Hub_SCFRSim_30runs.csv"  # 请修改
)

EXPECTED_RUNS = 30
NODES = 100
DAYS = 101
EXPECTED_ROWS_PER_RUN = NODES * DAYS
EXPECTED_TOTAL_ROWS = EXPECTED_RUNS * EXPECTED_ROWS_PER_RUN

df = pd.read_csv(csv_path)
df["isDisrupted"] = df["isDisrupted"].astype(bool)

print("=" * 60)
print("A1_Hub+SCF-RSim 数据验证")
print("=" * 60)

# 1. 行数
assert len(df) == EXPECTED_TOTAL_ROWS, f"行数异常：{len(df)}"
print(f"✅ 数据行数正确: {len(df)}（含表头共 {len(df) + 1} 行）")

# 2. runId 分布
run_counts = df.groupby("runId").size()
assert len(run_counts) == EXPECTED_RUNS, f"runId 数量异常：{len(run_counts)}"
assert (run_counts == EXPECTED_ROWS_PER_RUN).all(), "存在 runId 行数异常"
print(f"✅ runId 1~{EXPECTED_RUNS} 齐全，每个 {EXPECTED_ROWS_PER_RUN} 行")

# 3. 重复记录
duplicates = df.duplicated(subset=["runId", "time", "nodeId"]).sum()
assert duplicates == 0, f"存在 {duplicates} 条重复记录"
print("✅ 无重复记录")

# 4. 策略列
assert df["strategy"].unique()[0] == "SCF_RSim", "策略列异常"
print("✅ 策略列为 SCF_RSim")

# 5. 场景列
assert df["scenario"].unique()[0] == "A1_Hub", "场景列异常"
print("✅ 场景列为 A1_Hub")

# 6. 中断逻辑（抽查每个 runId）
errors = []
for rid in range(1, EXPECTED_RUNS + 1):
    run = df[df["runId"] == rid]
    disrupted = run[run["isDisrupted"] == True]

    if len(disrupted) == 0:
        errors.append(f"runId {rid}: 无中断节点")
        continue

    first_time = disrupted["time"].min()
    if first_time != 10:
        errors.append(f"runId {rid}: 首次中断时间 {first_time}，预期10")
        continue

    nodes = disrupted["nodeId"].unique()
    if len(nodes) != 1:
        errors.append(f"runId {rid}: 中断节点数 {len(nodes)}，预期1")
        continue

    target = nodes[0]
    node_data = run[run["nodeId"] == target]
    interrupted_period = node_data[node_data["isDisrupted"] == True]

    if (interrupted_period["orderFulfillmentRate"] != 0).any():
        errors.append(f"runId {rid}: 中断期间履行率不为0")
        continue

    pre = node_data[node_data["time"] == 9]["orderFulfillmentRate"].values
    if len(pre) == 0:
        errors.append(f"runId {rid}: 无 time=9 数据")
        continue
    recovered = node_data[
        (node_data["isDisrupted"] == False) & (node_data["time"] >= 24)
    ]
    if len(recovered) == 0:
        errors.append(f"runId {rid}: 无恢复后数据")
        continue
    rec_avg = recovered["orderFulfillmentRate"].mean()
    if abs(rec_avg - pre[0]) / pre[0] > 0.05:
        errors.append(
            f"runId {rid}: 恢复后 {rec_avg:.3f} vs 中断前 {pre[0]:.3f} 偏差>5%"
        )

if len(errors) == 0:
    print("✅ 所有 runId 中断逻辑正常")
else:
    for err in errors:
        print(f"   ❌ {err}")

# 7. 网络整体趋势（抽查）
print("\n网络整体履行率趋势（抽查 runId=1）:")
run = df[df["runId"] == 1]
net = run.groupby("time")["orderFulfillmentRate"].mean()
pre = net.loc[:9].mean()
during = net.loc[10:23].mean()
post = net.loc[24:30].mean()
print(f"  中断前: {pre:.4f}, 中断期间: {during:.4f}, 恢复后: {post:.4f}")
if during < pre and post > during:
    print("  ✅ 趋势正确（下降后回升）")
else:
    print("  ⚠️ 趋势异常")

print("\n" + "=" * 60)
print("✅ A1_Hub+SCF-RSim 验证通过" if len(errors) == 0 else "⚠️ 部分检查未通过")
