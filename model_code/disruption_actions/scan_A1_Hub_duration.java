// A1_Hub duration scan | hub node disrupted for durationValue days
// Reconstructed from the version used to produce the archived dataset.
// Consistency with the archived data is checkable: disrupted-node count and
// trigger day are verified by the validation scripts in src/.
// Paste into: Main -> Event testDisruption -> Action
// 中断度数最高的节点，持续时间由实验参数 durationValue 控制（7 / 14 / 30）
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
    target.disruptedDaysLeft = durationValue;
    traceln("A1_Hub 中断触发：节点 " + target.getName()
            + "，度=" + maxDegree + "，持续" + durationValue + "天");
}
