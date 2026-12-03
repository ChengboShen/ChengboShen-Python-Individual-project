
from datetime import datetime


# ==================================================
# BasketRepository Class
# 购物篮数据访问类
# ==================================================

class BasketRepository:

    # Define the common SQL query
    # 定义公共SQL查询语句
    BASE_QUERY = """
        SELECT
            basket_items.record_id,
            transactions.basket_id,
            members.member_id,
            transactions.transaction_date,
            items.item_name

        FROM basket_items

        INNER JOIN transactions
        ON basket_items.basket_id =
           transactions.basket_id

        INNER JOIN members
        ON transactions.member_id =
           members.member_id

        INNER JOIN items
        ON basket_items.item_id =
           items.item_id
    """

    def __init__(self, connection):

        # Check the database connection
        # 检查数据库连接
        if connection is None:
            raise ValueError(
                "Database connection is required."
            )

        self.connection = connection

    # ==============================================
    # 1. Execute SQL Query
    # 1. 执行SQL查询
    # ==============================================

    def _execute_query(self, query, parameters=()):

        # Create a database cursor
        # 创建数据库游标
        cursor = self.connection.cursor()

        try:

            # Execute the parameterised query
            # 执行参数化查询
            cursor.execute(query, parameters)

            # Retrieve all matching records
            # 获取所有符合条件的记录
            records = cursor.fetchall()

            return records

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()

    # ==============================================
    # 2. Validate Member ID
    # 2. 验证会员编号
    # ==============================================

    def _validate_member_id(self, member_id):

        # Check the data type
        # 检查数据类型
        if type(member_id) is not int:

            raise ValueError(
                "Member ID must be an integer."
            )

        # Check the member ID value
        # 检查会员编号的数值
        if member_id <= 0:

            raise ValueError(
                "Member ID must be greater than zero."
            )

        return member_id

    # ==============================================
    # 3. Normalise Item Name
    # 3. 商品名称标准化
    # ==============================================

    def _normalise_item_name(self, item_name):

        # Validate the input type
        # 验证输入的数据类型
        if not isinstance(item_name, str):

            raise ValueError(
                "Item name must be a string."
            )

        # Standardise the item name
        # 标准化商品名称
        item_name = " ".join(
            item_name.lower().split()
        )

        # Reject empty item names
        # 拒绝空商品名称
        if not item_name:

            raise ValueError(
                "Item name cannot be empty."
            )

        return item_name

    # ==============================================
    # 4. Normalise Date
    # 4. 日期标准化
    # ==============================================

    def normalise_date(self, date_input):

        # Validate the input type
        # 验证输入的数据类型
        if not isinstance(date_input, str):

            raise ValueError(
                "Date must be a string."
            )

        # Remove leading and trailing spaces
        # 删除日期前后的空格
        date_input = date_input.strip()

        if not date_input:

            raise ValueError(
                "Date cannot be empty."
            )

        # Define supported date formats
        # 定义支持的日期格式
        date_formats = [
            "%Y-%m-%d",
            "%d-%m-%Y"
        ]

        # Try each supported format
        # 尝试每一种支持的日期格式
        for date_format in date_formats:

            try:

                parsed_date = datetime.strptime(
                    date_input,
                    date_format
                )

                return parsed_date.date().isoformat()

            except ValueError:

                continue

        raise ValueError(
            "Invalid date. Use YYYY-MM-DD or DD-MM-YYYY."
        )

    # ==============================================
    # 5. Build Item Search Condition
    # 5. 构建商品查询条件
    # ==============================================

    def _build_item_condition(
        self,
        item_name,
        exact_match=True
    ):

        # Normalise the item name
        # 标准化商品名称
        item_name = self._normalise_item_name(
            item_name
        )

        # Validate the search mode
        # 验证查询模式
        if type(exact_match) is not bool:

            raise ValueError(
                "Exact match must be a boolean."
            )

        if exact_match:

            # Exact item search
            # 精确商品查询
            condition = "items.item_name = ?"

            parameter = item_name

        else:

            # Escape special wildcard characters
            # 转义特殊通配符
            keyword = item_name.replace("\\", "\\\\")
            keyword = keyword.replace("%", "\\%")
            keyword = keyword.replace("_", "\\_")

            # Partial item search
            # 模糊商品查询
            condition = (
                "items.item_name LIKE ? ESCAPE '\\'"
            )

            parameter = "%" + keyword + "%"

        return condition, parameter

    # ==============================================
    # 6. Retrieve All Purchase Records
    # 6. 查询所有商品购买记录
    # ==============================================

    def get_all_records(self):

        query = self.BASE_QUERY + """
            ORDER BY basket_items.record_id
        """

        return self._execute_query(query)

    # ==============================================
    # 7. Search by Member ID
    # 7. 根据会员编号查询
    # ==============================================

    def search_by_member(self, member_id):

        # Validate the member ID
        # 验证会员编号
        member_id = self._validate_member_id(
            member_id
        )

        query = self.BASE_QUERY + """
            WHERE members.member_id = ?

            ORDER BY
                transactions.transaction_date,
                basket_items.record_id
        """

        return self._execute_query(
            query,
            (member_id,)
        )

    # ==============================================
    # 8. Search by Item Name
    # 8. 根据商品名称查询
    # ==============================================

    def search_by_item(
        self,
        item_name,
        exact_match=True
    ):

        # Build the item search condition
        # 构建商品查询条件
        condition, parameter = (
            self._build_item_condition(
                item_name,
                exact_match
            )
        )

        query = self.BASE_QUERY

        query += " WHERE " + condition

        query += """
            ORDER BY
                transactions.transaction_date,
                basket_items.record_id
        """

        return self._execute_query(
            query,
            (parameter,)
        )

    # ==============================================
    # 9. Search by Date
    # 9. 根据购买日期查询
    # ==============================================

    def search_by_date(self, transaction_date):

        # Validate and normalise the date
        # 验证并标准化日期
        transaction_date = self.normalise_date(
            transaction_date
        )

        query = self.BASE_QUERY + """
            WHERE transactions.transaction_date = ?

            ORDER BY
                members.member_id,
                basket_items.record_id
        """

        return self._execute_query(
            query,
            (transaction_date,)
        )

    # ==============================================
    # 10. Search by Date Range
    # 10. 根据日期范围查询
    # ==============================================

    def search_by_date_range(
        self,
        start_date,
        end_date
    ):

        # Normalise both dates
        # 标准化起始日期和结束日期
        start_date = self.normalise_date(
            start_date
        )

        end_date = self.normalise_date(
            end_date
        )

        # Validate the date range
        # 验证日期范围
        if start_date > end_date:

            raise ValueError(
                "Start date cannot be later than end date."
            )

        query = self.BASE_QUERY + """
            WHERE transactions.transaction_date
            BETWEEN ? AND ?

            ORDER BY
                transactions.transaction_date,
                members.member_id,
                basket_items.record_id
        """

        return self._execute_query(
            query,
            (start_date, end_date)
        )

    # ==============================================
    # 11. Multiple Criteria Filtering
    # 11. 多条件组合筛选
    # ==============================================

    def filter_records(
        self,
        member_id=None,
        item_name=None,
        start_date=None,
        end_date=None,
        exact_match=True
    ):

        # Store filter conditions and parameters
        # 保存筛选条件与参数
        conditions = []
        parameters = []

        # ------------------------------------------
        # Member Filter
        # 会员编号筛选
        # ------------------------------------------

        if member_id is not None:

            member_id = self._validate_member_id(
                member_id
            )

            conditions.append(
                "members.member_id = ?"
            )

            parameters.append(member_id)

        # ------------------------------------------
        # Item Filter
        # 商品名称筛选
        # ------------------------------------------

        if type(exact_match) is not bool:

            raise ValueError(
                "Exact match must be a boolean."
            )

        if item_name is not None:

            condition, parameter = (
                self._build_item_condition(
                    item_name,
                    exact_match
                )
            )

            conditions.append(condition)

            parameters.append(parameter)

        # ------------------------------------------
        # Date Filter
        # 日期筛选
        # ------------------------------------------

        if start_date is not None:

            start_date = self.normalise_date(
                start_date
            )

        if end_date is not None:

            end_date = self.normalise_date(
                end_date
            )

        # Check the date range
        # 检查日期范围
        if start_date is not None and end_date is not None:

            if start_date > end_date:

                raise ValueError(
                    "Start date cannot be later than end date."
                )

        # Add the start date condition
        # 添加起始日期条件
        if start_date is not None:

            conditions.append(
                "transactions.transaction_date >= ?"
            )

            parameters.append(start_date)

        # Add the end date condition
        # 添加结束日期条件
        if end_date is not None:

            conditions.append(
                "transactions.transaction_date <= ?"
            )

            parameters.append(end_date)

        # ------------------------------------------
        # Build SQL Query
        # 构建SQL查询
        # ------------------------------------------

        query = self.BASE_QUERY

        if conditions:

            query += " WHERE "

            query += " AND ".join(conditions)

        query += """
            ORDER BY
                transactions.transaction_date,
                members.member_id,
                basket_items.record_id
        """

        # Execute the query and return results
        # 执行查询并返回结果
        return self._execute_query(
            query,
            tuple(parameters)
        )
