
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
