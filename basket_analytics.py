from item_graph import ItemGraph


# ==================================================
# BasketAnalytics Class
# 购物篮数据分析类
# ==================================================

class BasketAnalytics:

    def __init__(self, connection):

        if connection is None:

            raise ValueError(
                "Database connection is required."
            )

        self.connection = connection

    # ==================================================
    # Part 1: Common Helper Methods
    # 第一部分：公共辅助方法
    # ==================================================

    def _execute_query(self, query, parameters=()):

        # Create a database cursor
        # 创建数据库游标
        cursor = self.connection.cursor()

        try:

            cursor.execute(query, parameters)

            records = cursor.fetchall()

            return records

        finally:

            cursor.close()

    def _validate_limit(self, limit):

        # Validate the result limit
        # 验证查询结果数量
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
    # Part 2: Dataset Summary
    # 第二部分：数据集基本统计
    # ==================================================

    def get_dataset_summary(self):

        query = """
            SELECT
                COUNT(basket_items.record_id),
                COUNT(DISTINCT transactions.member_id),
                COUNT(DISTINCT basket_items.item_id),
                COUNT(DISTINCT basket_items.basket_id),
                MIN(transactions.transaction_date),
                MAX(transactions.transaction_date)

            FROM basket_items

            INNER JOIN transactions
            ON basket_items.basket_id =
               transactions.basket_id
        """

        records = self._execute_query(query)

        result = records[0]

        summary = {
            "total_records": result[0],
            "active_members": result[1],
            "purchased_items": result[2],
            "total_baskets": result[3],
            "start_date": result[4],
            "end_date": result[5]
        }

        return summary

    # ==================================================
    # Part 3: Product Frequency Analysis
    # 第三部分：商品购买频率分析
    # ==================================================

    def _rank_items(self, limit, descending):

        limit = self._validate_limit(limit)

        if descending:

            direction = "DESC"

        else:

            direction = "ASC"

        query = """
            SELECT
                items.item_name,

                COUNT(basket_items.record_id)
                AS purchase_count

            FROM basket_items

            INNER JOIN items
            ON basket_items.item_id =
               items.item_id

            GROUP BY
                items.item_id,
                items.item_name

            ORDER BY purchase_count
        """

        query += " " + direction

        query += """
            , items.item_name ASC

            LIMIT ?
        """

        return self._execute_query(
            query,
            (limit,)
        )

    # Most frequently purchased items
    # 最常购买的商品
    def get_most_purchased_items(self, limit=10):

        return self._rank_items(
            limit,
            descending=True
        )

    # Least frequently purchased items
    # 最少购买的商品
    def get_least_purchased_items(self, limit=10):

        return self._rank_items(
            limit,
            descending=False
        )

    # ==================================================
    # Part 4: Member Activity Analysis
    # 第四部分：会员活跃度分析
    # ==================================================

    def get_most_active_members(self, limit=10):

        limit = self._validate_limit(limit)

        # Count baskets and purchase records per member
        # 统计每位会员的购物篮及购买记录数量
        query = """
            SELECT

                transactions.member_id,

                COUNT(DISTINCT transactions.basket_id)
                AS basket_count,

                COUNT(basket_items.record_id)
                AS purchase_count

            FROM basket_items

            INNER JOIN transactions
            ON basket_items.basket_id =
               transactions.basket_id

            GROUP BY transactions.member_id

            ORDER BY
                basket_count DESC,
                purchase_count DESC,
                transactions.member_id ASC

            LIMIT ?
        """

        return self._execute_query(
            query,
            (limit,)
        )

    # ==================================================
    # Part 5: Daily and Monthly Activity
    # 第五部分：每日及每月购买趋势
    # ==================================================

    def get_daily_activity(self):

        # Group purchase records by transaction date
        # 根据购买日期对购买记录进行分组
        query = """
            SELECT

                transactions.transaction_date,

                COUNT(DISTINCT transactions.basket_id)
                AS basket_count,

                COUNT(basket_items.record_id)
                AS purchase_count

            FROM basket_items

            INNER JOIN transactions
            ON basket_items.basket_id =
               transactions.basket_id

            GROUP BY transactions.transaction_date

            ORDER BY transactions.transaction_date ASC
        """

        return self._execute_query(query)

    def get_monthly_activity(self):

        # Extract the year and month from each date
        # 从购买日期中提取年份和月份
        query = """
            SELECT

                strftime(
                    '%Y-%m',
                    transactions.transaction_date
                ) AS transaction_month,

                COUNT(DISTINCT transactions.basket_id)
                AS basket_count,

                COUNT(basket_items.record_id)
                AS purchase_count

            FROM basket_items

            INNER JOIN transactions
            ON basket_items.basket_id =
               transactions.basket_id

            GROUP BY transaction_month

            ORDER BY transaction_month ASC
        """

        return self._execute_query(query)


    # ==================================================
    # Part 6: Basket Size Analysis
    # 第六部分：购物篮大小分析
    # ==================================================

    def get_basket_sizes(self):

        # Calculate the size of each basket
        # 计算每个购物篮的大小
        query = """
            SELECT
                transactions.basket_id,
                transactions.member_id,
                transactions.transaction_date,

                COUNT(basket_items.record_id)
                AS basket_size,

                COUNT(DISTINCT basket_items.item_id)
                AS unique_items

            FROM transactions

            INNER JOIN basket_items
            ON transactions.basket_id =
               basket_items.basket_id

            GROUP BY
                transactions.basket_id,
                transactions.member_id,
                transactions.transaction_date

            ORDER BY transactions.basket_id ASC
        """

        return self._execute_query(query)

    # --------------------------------------------------
    # Basket Size Statistics
    # 购物篮大小统计
    # --------------------------------------------------

    def get_basket_size_statistics(self):

        records = self.get_basket_sizes()

        # Extract basket sizes into a list
        # 将购物篮大小提取到列表中
        sizes = []

        for record in records:

            sizes.append(record[3])

        count = len(sizes)

        # Handle an empty dataset
        # 处理空数据集
        if count == 0:

            return {
                "total_baskets": 0,
                "total_records": 0,
                "mean": None,
                "median": None,
                "min": None,
                "max": None,
                "std": None
            }

        # Calculate total and mean basket size
        # 计算购物篮大小总和及平均值
        total = sum(sizes)

        mean_size = total / count

        # Sort basket sizes
        # 对购物篮大小进行排序
        sorted_sizes = sorted(sizes)

        # Calculate the median
        # 计算中位数
        middle = count // 2

        if count % 2 == 0:

            median_size = (
                sorted_sizes[middle - 1]
                + sorted_sizes[middle]
            ) / 2

        else:

            median_size = sorted_sizes[middle]

        # Calculate minimum and maximum
        # 计算最小值及最大值
        min_size = sorted_sizes[0]

        max_size = sorted_sizes[-1]

        # Calculate the sample standard deviation
        # 计算样本标准差
        squared_difference = 0

        for size in sizes:

            squared_difference += (
                size - mean_size
            ) ** 2

        if count > 1:

            variance = squared_difference / (count - 1)

            std_size = variance ** 0.5

        else:

            std_size = None

        # Store the results in a dictionary
        # 使用字典保存统计结果
        statistics = {
            "total_baskets": count,
            "total_records": total,
            "mean": mean_size,
            "median": median_size,
            "min": min_size,
            "max": max_size,
            "std": std_size
        }

        return statistics

    # --------------------------------------------------
    # Basket Size Distribution
    # 购物篮大小频率分布
    # --------------------------------------------------

    def get_basket_size_distribution(self):

        records = self.get_basket_sizes()

        # Store the frequency of each basket size
        # 保存每种购物篮大小的出现频率
        distribution = {}

        for record in records:

            basket_size = record[3]

            if basket_size in distribution:

                distribution[basket_size] += 1

            else:

                distribution[basket_size] = 1

        # Convert the dictionary into a list of tuples
        # 将字典转换为元组列表
        results = list(distribution.items())

        # Sort by basket size
        # 按购物篮大小排序
        results = sorted(
            results,
            key=lambda record: record[0]
        )

        return results

    # --------------------------------------------------
    # Largest Baskets
    # 最大购物篮排名
    # --------------------------------------------------

    def get_largest_baskets(self, limit=10):

        limit = self._validate_limit(limit)

        records = self.get_basket_sizes()

        # Sort by basket size in descending order
        # 按购物篮大小降序排列
        # Use basket ID to resolve equal sizes
        # 大小相同时按购物篮编号排列
        ranked_baskets = sorted(
            records,
            key=lambda record: (
                -record[3],
                record[0]
            )
        )

        return ranked_baskets[:limit]


    # ==================================================
    # Part 7: Item Co-occurrence Graph
    # 第七部分：商品共现图
    # ==================================================

    def build_item_graph(self):

        # Retrieve basket IDs and item names
        # 获取购物篮编号和商品名称
        query = """
            SELECT
                basket_items.basket_id,
                items.item_name

            FROM basket_items

            INNER JOIN items
            ON basket_items.item_id =
               items.item_id

            ORDER BY
                basket_items.basket_id ASC,
                basket_items.record_id ASC
        """

        records = self._execute_query(query)

        # Create a new graph
        # 创建一个新的商品共现图
        graph = ItemGraph()

        current_basket_id = None

        basket_items = []

        # Group purchase records by basket ID
        # 根据购物篮编号对购买记录进行分组
        for basket_id, item_name in records:

            # Check whether a new basket has started
            # 检查是否开始处理新的购物篮
            if basket_id != current_basket_id:

                # Add the previous basket to the graph
                # 将上一个购物篮加入图结构
                if basket_items:

                    graph.add_basket(basket_items)

                # Start collecting a new basket
                # 开始收集新购物篮的商品
                current_basket_id = basket_id

                basket_items = []

            basket_items.append(item_name)

        # Add the final basket
        # 将最后一个购物篮加入图结构
        if basket_items:

            graph.add_basket(basket_items)

        return graph

    # --------------------------------------------------
    # Item Graph Summary
    # 商品共现图基本统计
    # --------------------------------------------------

    def get_item_graph_summary(self):

        graph = self.build_item_graph()

        return graph.get_graph_summary()

    # ==================================================
    # Part 8: Frequent Item Pairs
    # 第八部分：高频商品组合
    # ==================================================

    def get_frequent_item_pairs(self, limit=10):

        limit = self._validate_limit(limit)

        # Build the graph using current database records
        # 使用当前数据库记录构建图
        graph = self.build_item_graph()

        return graph.get_frequent_pairs(limit)

    # ==================================================
    # Part 9: Related Item Recommendations
    # 第九部分：商品关联推荐
    # ==================================================

    def get_related_items(self, item_name, limit=10):

        limit = self._validate_limit(limit)

        graph = self.build_item_graph()

        # Return related items ranked by edge weights
        # 返回按照边权重排名的关联商品
        return graph.get_related_items(
            item_name,
            limit
        )

    # ==================================================
    # Part 10: Related Item Search
    # 第十部分：关联商品搜索
    # ==================================================

    def search_related_items(
        self,
        item_name,
        max_depth=None
    ):

        graph = self.build_item_graph()

        # Search related items using BFS
        # 使用广度优先搜索查找关联商品
        return graph.breadth_first_search(
            item_name,
            max_depth
        )


