// A1 | single manufacturer disruption (14 days)
// Reconstructed from the version used to produce the archived dataset.
// Consistency with the archived data is checkable: disrupted-node count and
// trigger day are verified by the validation scripts in src/.
// Paste into: Main -> Event testDisruption -> Action
// 中断第一个生产型节点（productionCapacity > 0），持续 DISRUPTION_DURATION 天
SCFNode target = null;
for (SCFNode node : SCFNode) {
    if (node.productionCapacity > 0) {
        target = node;
        break;
    }
}
if (target != null) {
    target.isDisrupted = true;
    target.disruptedDaysLeft = DISRUPTION_DURATION; // 14
    traceln("A1 中断触发：" + target.getName());
}
