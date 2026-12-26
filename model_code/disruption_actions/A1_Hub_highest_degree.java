// A1_Hub | highest-degree (hub) node disruption (14 days)
// Reconstructed from the version used to produce the archived dataset.
// Consistency with the archived data is checkable: disrupted-node count and
// trigger day are verified by the validation scripts in src/.
// Paste into: Main -> Event testDisruption -> Action
// 中断度数最高的节点，持续 DISRUPTION_DURATION 天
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
    traceln("A1_Hub 中断触发：节点 " + target.getName() + "，度=" + maxDegree);
}
