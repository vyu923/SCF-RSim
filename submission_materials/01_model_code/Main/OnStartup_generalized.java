// ============================================================================
// TEMPLATE (not extracted): scenario-neutral variant of Main -> On startup.
// Use this when you want one model build to serve every scenario, instead of
// pasting the per-scenario folder. The network generation below is unchanged.
//
// Requires these Main variables to be set by the experiment before the run:
//   currentScenario  "A1" | "A1_Hub" | "A1_Multi" | "C1" | "C1_Plus"
//   currentStrategy  "S0" | "SCF_RSim"
//   shockMultiplierValue   used only by the C1 intensity sweep
//   durationValue          used only by the A1_Hub duration sweep
// ============================================================================

// Set once per machine.
String OUT_DIR = "/path/to/simulation_results/";

// Reproduce the archived file naming.
String stratTag = currentStrategy.equals("S0") ? "S0" : "SCFRSim";
String tag = currentScenario + "_" + stratTag;

if (currentScenario.equals("C1") && Math.abs(shockMultiplierValue - 0.6) > 1e-9) {
    tag = tag + "_M" + shockMultiplierValue;          // C1_S0_M0.2 ... M0.8
} else if (currentScenario.equals("A1_Hub") && durationValue != 14) {
    tag = tag + "_D" + durationValue;                 // A1_Hub_S0_D7 / D30
}
// The A1_Hub sweep at durationValue = 14 maps to the archived baseline name
// A1_Hub_S0_30runs.csv, i.e. no _D suffix. If you want it separated, append the
// suffix unconditionally for that batch.

csvPath = OUT_DIR + tag + "_30runs.csv";

// Reset state so a previous run cannot leak in
financialShockMultiplier = 1.0;
shockEndTime = -1.0;

// ============================
// 1. 无标度网络生成 (Barabási-Albert)
// ============================
int m0 = 5;          // 初始节点数
int m = 2;           // 每个新节点连接数
int totalNodes = 100;

java.util.List<SCFNode> network = new java.util.ArrayList<>();

// 创建初始 m0 个节点
for (int i = 0; i < m0; i++) {
    SCFNode n = add_SCFNode();
    network.add(n);
}

// 初始节点全连接
for (int i = 0; i < m0; i++) {
    for (int j = i + 1; j < m0; j++) {
        connect(network.get(i), network.get(j));
    }
}

// 添加剩余节点（优先连接）
for (int i = m0; i < totalNodes; i++) {
    SCFNode newNode = add_SCFNode();
    // 计算当前网络总度数
    double sumDegree = 0;
    for (SCFNode n : network) {
        sumDegree += n.degree();
    }
    // 选择 m 个不同的目标节点
    java.util.List<SCFNode> targets = new java.util.ArrayList<>();
    for (int k = 0; k < m; k++) {
        double r = uniform(0, sumDegree);
        double cum = 0;
        SCFNode selected = null;
        for (SCFNode n : network) {
            cum += n.degree();
            if (cum >= r) {
                selected = n;
                break;
            }
        }
        if (selected != null && !targets.contains(selected)) {
            targets.add(selected);
            sumDegree -= selected.degree();
        }
    }
    // 建立连接
    for (SCFNode t : targets) {
        connect(newNode, t);
    }
    network.add(newNode);
}
traceln("无标度网络生成完成，节点总数：" + network.size());

// ============================
// 2. 写入 CSV 表头（仅当文件不存在时）
// ============================
java.io.File f = new java.io.File(csvPath);
if (!f.exists()) {
    try (java.io.FileWriter fw = new java.io.FileWriter(csvPath, false)) {
        fw.write("runId,scenario,strategy,time,nodeId,healthScore,orderFulfillmentRate,isDisrupted,liquidityRatio,effectiveLiquidity,financialShockMultiplier,degree\n");
        traceln("CSV 表头写入成功：" + csvPath);
    } catch (Exception e) {
        traceln("写入表头失败：" + e.getMessage());
    }
}
