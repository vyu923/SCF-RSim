// A1_Multi | three highest-degree nodes disrupted simultaneously (14 days)
// Reconstructed from the version used to produce the archived dataset.
// Consistency with the archived data is checkable: disrupted-node count and
// trigger day are verified by the validation scripts in src/.
// Paste into: Main -> Event testDisruption -> Action
// 同时中断度数最高的 3 个节点，持续 DISRUPTION_DURATION 天
int multiCount = 3;
java.util.List<SCFNode> sortedNodes = new java.util.ArrayList<SCFNode>();
for (SCFNode node : SCFNode) {
    sortedNodes.add(node);
}
// 按度数降序排序（使用 Collections.sort 避免 lambda 兼容性问题）
java.util.Collections.sort(sortedNodes, new java.util.Comparator<SCFNode>() {
    public int compare(SCFNode a, SCFNode b) {
        return Integer.compare(b.degree(), a.degree());
    }
});
for (int i = 0; i < Math.min(multiCount, sortedNodes.size()); i++) {
    SCFNode target = sortedNodes.get(i);
    target.isDisrupted = true;
    target.disruptedDaysLeft = DISRUPTION_DURATION; // 14
    traceln("A1_Multi 中断触发：节点 " + target.getName() + "，度=" + target.degree());
}
