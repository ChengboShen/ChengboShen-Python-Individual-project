
# ==================================================
# BasketAnalytics Class
# 购物篮数据分析类
# ==================================================

class BasketAnalytics:

    def __init__(self, connection):

        # Validate the database connection
        # 验证数据库连接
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

    # --------------------------------------------------
    # Validate Result Limit
    # 验证查询结果数量
    # --------------------------------------------------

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
    # Part 2: Dataset Summary
    # 第二部分：数据集基本统计
    # ==================================================

    def get_dataset_summary(self):

        # Calculate summary statistics from purchase records
        # 根据购买记录计算基本统计数据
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

        # Store summary statistics in a dictionary
        # 使用字典保存基本统计结果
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

        # Determine the sorting direction
        # 确定排序方向
        if descending:

            direction = "DESC"

        else:

            direction = "ASC"

        # Group purchase records by item
        # 根据商品对购买记录进行分组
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

        # Apply the sorting direction
        # 添加排序方向
        query += " " + direction

        # Sort items with equal counts alphabetically
        # 对购买次数相同的商品按照字母顺序排列
        query += """
            , items.item_name ASC

            LIMIT ?
        """

        return self._execute_query(
            query,
            (limit,)
        )

    # --------------------------------------------------
    # Most Frequently Purchased Items
    # 最常购买的商品
    # --------------------------------------------------

    def get_most_purchased_items(self, limit=10):

        return self._rank_items(
            limit,
            descending=True
        )

    # --------------------------------------------------
    # Least Frequently Purchased Items
    # 最少购买的商品
    # --------------------------------------------------

    def get_least_purchased_items(self, limit=10):

        return self._rank_items(
            limit,
            descending=False
        )
