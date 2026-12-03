
# ==================================================
# Item Co-occurrence Graph
# 商品共现图
# ==================================================

class ItemGraph:

    def __init__(self):

        # Store the graph using an adjacency list
        # 使用邻接表存储图结构
        self._adjacency = {}

    # ==================================================
    # Part 1: Common Helper Methods
    # 第一部分：公共辅助方法
    # ==================================================

    def _normalise_item_name(self, item_name):

        if not isinstance(item_name, str):

            raise ValueError(
                "Item name must be a string."
            )

        item_name = " ".join(
            item_name.lower().split()
        )

        if not item_name:

            raise ValueError(
                "Item name cannot be empty."
            )

        return item_name

    def _validate_limit(self, limit):

        if type(limit) is not int:

            raise ValueError(
                "Limit must be an integer."
            )

        if limit <= 0:

            raise ValueError(
                "Limit must be greater than zero."
            )

        return limit

    # ==================================================
    # Part 2: Graph Construction
    # 第二部分：图结构构建
    # ==================================================

    def add_basket(self, items):

        # Validate the basket input
        # 验证购物篮输入
        if not isinstance(items, (list, tuple)):

            raise ValueError(
                "Basket items must be a list or tuple."
            )

        # Remove duplicate items within one basket
        # 去除同一个购物篮中的重复商品
        unique_items = []

        seen_items = set()

        for item_name in items:

            item_name = self._normalise_item_name(
                item_name
            )

            if item_name not in seen_items:

                seen_items.add(item_name)

                unique_items.append(item_name)

        # Create a vertex for each unique item
        # 为每种不同商品创建顶点
        for item_name in unique_items:

            if item_name not in self._adjacency:

                self._adjacency[item_name] = {}

        # Create an edge for each pair of items
        # 为每对商品创建关联边
        for i in range(len(unique_items)):

            for j in range(i + 1, len(unique_items)):

                item_a = unique_items[i]

                item_b = unique_items[j]

                # Increase the existing edge weight
                # 增加已有边的权重
                if item_b in self._adjacency[item_a]:

                    weight = (
                        self._adjacency[item_a][item_b]
                        + 1
                    )

                else:

                    weight = 1

                # Store both directions
                # 保存无向图的双向关联
                self._adjacency[item_a][item_b] = weight

                self._adjacency[item_b][item_a] = weight

    # ==================================================
    # Part 3: Basic Graph Queries
    # 第三部分：基础图查询
    # ==================================================

    def get_nodes(self):

        return list(self._adjacency.keys())

    def get_edge_weight(self, item_a, item_b):

        item_a = self._normalise_item_name(item_a)

        item_b = self._normalise_item_name(item_b)

        if item_a not in self._adjacency:

            return 0

        return self._adjacency[item_a].get(
            item_b,
            0
        )

    def get_graph_summary(self):

        # Count vertices
        # 统计顶点数量
        node_count = len(self._adjacency)

        # Count all adjacency entries
        # 统计所有邻接关系
        edge_count = 0

        for item_name in self._adjacency:

            edge_count += len(
                self._adjacency[item_name]
            )

        # Each undirected edge is stored twice
        # 每条无向边被保存了两次
        edge_count = edge_count // 2

        return {
            "node_count": node_count,
            "edge_count": edge_count
        }

    # ==================================================
    # Part 4: Quicksort Algorithm
    # 第四部分：快速排序算法
    # ==================================================

    def _quick_sort(self, records, key):

        # Base case for recursion
        # 递归结束条件
        if len(records) <= 1:

            return records

        # Select the middle element as the pivot
        # 选择中间元素作为基准值
        pivot = records[len(records) // 2]

        pivot_key = key(pivot)

        smaller = []

        equal = []

        larger = []

        # Partition records into three groups
        # 将记录划分为三个部分
        for record in records:

            record_key = key(record)

            if record_key < pivot_key:

                smaller.append(record)

            elif record_key == pivot_key:

                equal.append(record)

            else:

                larger.append(record)

        # Recursively sort and combine the groups
        # 递归排序并合并各部分
        return (
            self._quick_sort(smaller, key)
            + equal
            + self._quick_sort(larger, key)
        )

    # ==================================================
    # Part 5: Frequent Item Pairs
    # 第五部分：高频商品组合
    # ==================================================

    def get_frequent_pairs(self, limit=10):

        limit = self._validate_limit(limit)

        pairs = []

        # Visit each vertex and its neighbours
        # 遍历每个顶点及其邻居
        for item_a in self._adjacency:

            for item_b in self._adjacency[item_a]:

                # Include each undirected edge only once
                # 每条无向边只统计一次
                if item_a < item_b:

                    weight = (
                        self._adjacency[item_a][item_b]
                    )

                    pairs.append((
                        item_a,
                        item_b,
                        weight
                    ))

        # Rank pairs using the implemented quicksort
        # 使用自主实现的快速排序进行排名
        ranked_pairs = self._quick_sort(
            pairs,
            key=lambda record: (
                -record[2],
                record[0],
                record[1]
            )
        )

        return ranked_pairs[:limit]

    # ==================================================
    # Part 6: Related Item Recommendations
    # 第六部分：商品关联推荐
    # ==================================================

    def get_related_items(self, item_name, limit=10):

        item_name = self._normalise_item_name(
            item_name
        )

        limit = self._validate_limit(limit)

        # Return an empty list for an unknown item
        # 商品不存在时返回空列表
        if item_name not in self._adjacency:

            return []

        recommendations = []

        # Retrieve neighbouring items and edge weights
        # 获取相邻商品及边权重
        for neighbour in self._adjacency[item_name]:

            weight = (
                self._adjacency[item_name][neighbour]
            )

            recommendations.append((
                neighbour,
                weight
            ))

        # Rank by weight and then by item name
        # 按权重及商品名称进行排序
        recommendations = self._quick_sort(
            recommendations,
            key=lambda record: (
                -record[1],
                record[0]
            )
        )

        return recommendations[:limit]

    # ==================================================
    # Part 7: Breadth-First Search
    # 第七部分：广度优先搜索
    # ==================================================

    def breadth_first_search(
        self,
        start_item,
        max_depth=None
    ):

        start_item = self._normalise_item_name(
            start_item
        )

        # Validate the optional search depth
        # 验证可选的搜索深度
        if max_depth is not None:

            if type(max_depth) is not int:

                raise ValueError(
                    "Maximum depth must be an integer."
                )

            if max_depth < 0:

                raise ValueError(
                    "Maximum depth cannot be negative."
                )

        if start_item not in self._adjacency:

            return []

        # Record discovered vertices
        # 记录已经发现的顶点
        visited = {start_item}

        # Initialise the queue with the starting vertex
        # 使用起始顶点初始化队列
        queue = [(start_item, 0)]

        # Use an index instead of removing the first element
        # 使用索引代替删除列表首元素
        front = 0

        results = []

        while front < len(queue):

            current_item, depth = queue[front]

            front += 1

            results.append((
                current_item,
                depth
            ))

            # Stop expanding at the maximum depth
            # 到达最大深度后不再继续扩展
            if max_depth is not None:

                if depth >= max_depth:

                    continue

            # Visit all unvisited neighbouring vertices
            # 访问所有尚未发现的相邻顶点
            for neighbour in self._adjacency[current_item]:

                if neighbour not in visited:

                    visited.add(neighbour)

                    queue.append((
                        neighbour,
                        depth + 1
                    ))

        return results
