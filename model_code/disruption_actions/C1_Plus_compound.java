// C1_Plus | compound: financial shock (M=0.6, 90 days) + hub node disruption (14 days)
// Reconstructed from the version used to produce the archived dataset.
// Consistency with the archived data is checkable: disrupted-node count and
// trigger day are verified by the validation scripts in src/.
// Paste into: Main -> Event testDisruption -> Action
// 复合场景：金融传染 + 物理中断（度数最高节点）
financialShockMultiplier = 0.6;
shockEndTime = time() + 90;
traceln("C1_Plus 金融传染触发：乘数=0.6，结束时间=" + shockEndTime);

SCFNode target = null;
int maxDegree = -1;
for (SCFNode node : SCFNode) {
    int d = node.degree();
    if (d > maxDegree) {
        maxDegree = d;
        target = node;
    }
}
if (target != null) {
    target.isDisrupted = true;
    target.disruptedDaysLeft = DISRUPTION_DURATION; // 14
    traceln("C1_Plus 物理中断触发：节点 " + target.getName() + "，度=" + maxDegree);
}
