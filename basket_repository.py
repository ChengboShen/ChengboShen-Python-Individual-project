
from datetime import datetime


# ==================================================
# BasketRepository Class
# 购物篮数据访问类
# ==================================================

class BasketRepository:

    def __init__(self, connection):

        # Check whether a database connection is available
        # 检查数据库连接是否可用
        if connection is None:
            raise ValueError("Database connection is required.")

        # Store the existing database connection
        # 保存现有的数据库连接
        self.connection = connection

    # ==============================================
    # 1. Retrieve All Purchase Records
    # 1. 查询所有商品购买记录
    # ==============================================

    def get_all_records(self):

        cursor = self.connection.cursor()

        try:

            # Retrieve purchase records using SQL joins
            # 使用SQL连接查询获取购买记录
            cursor.execute("""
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

                ORDER BY basket_items.record_id
            """)

            records = cursor.fetchall()

            return records

        finally:

            cursor.close()

    # ==============================================
    # 2. Search by Member ID
    # 2. 根据会员编号查询
    # ==============================================

    def search_by_member(self, member_id):

        # Validate the member ID
        # 验证会员编号
        if type(member_id) is not int:
            raise ValueError(
                "Member ID must be an integer."
            )

        if member_id <= 0:
            raise ValueError(
                "Member ID must be greater than zero."
            )

        cursor = self.connection.cursor()

        try:

            cursor.execute("""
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

                WHERE members.member_id = ?

                ORDER BY
                    transactions.transaction_date,
                    basket_items.record_id
            """, (member_id,))

            records = cursor.fetchall()

            return records

        finally:

            cursor.close()

    # ==============================================
    # 3. Search by Item Name
    # 3. 根据商品名称查询
    # ==============================================

    def search_by_item(self, item_name, exact_match=True):

        # Validate the item name type
        # 验证商品名称的数据类型
        if not isinstance(item_name, str):
            raise ValueError(
                "Item name must be a string."
            )

        # Standardise the search keyword
        # 标准化商品查询关键词
        item_name = " ".join(
            item_name.lower().split()
        )

        if not item_name:
            raise ValueError(
                "Item name cannot be empty."
            )

        if type(exact_match) is not bool:
            raise ValueError(
                "Exact match must be a boolean."
            )

        cursor = self.connection.cursor()

        try:

            # Define the common SQL query
            # 定义公共SQL查询语句
            query = """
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

            if exact_match:

                # Exact product name search
                # 精确商品名称查询
                query += """
                    WHERE items.item_name = ?
                """

                parameter = item_name

            else:

                # Escape special wildcard characters
                # 转义特殊通配符
                parameter = item_name.replace("\\", "\\\\")
                parameter = parameter.replace("%", "\\%")
                parameter = parameter.replace("_", "\\_")

                # Partial product name search
                # 模糊商品名称查询
                query += """
                    WHERE items.item_name LIKE ? ESCAPE '\\'
                """

                parameter = "%" + parameter + "%"

            query += """
                ORDER BY
                    transactions.transaction_date,
                    basket_items.record_id
            """

            cursor.execute(query, (parameter,))

            records = cursor.fetchall()

            return records

        finally:

            cursor.close()

    # ==============================================
    # 4. Normalise Date
    # 4. 日期标准化
    # ==============================================

    def normalise_date(self, date_input):

        # Validate the input data type
        # 验证输入数据类型
        if not isinstance(date_input, str):

            raise ValueError(
                "Date must be a string."
            )

        # Remove leading and trailing spaces
        # 删除日期前后的空格
        date_input = date_input.strip()

        # Check whether the input is empty
        # 检查日期输入是否为空
        if not date_input:

            raise ValueError(
                "Date cannot be empty."
            )

        # Define the supported date formats
        # 定义支持的日期格式
        date_formats = [
            "%Y-%m-%d",
            "%d-%m-%Y"
        ]

        # Try each supported date format
        # 尝试每一种支持的日期格式
        for date_format in date_formats:

            try:

                # Convert the string into a datetime object
                # 将字符串转换为日期时间对象
                parsed_date = datetime.strptime(
                    date_input,
                    date_format
                )

                # Return the standard database date format
                # 返回统一的数据库日期格式
                return parsed_date.strftime(
                    "%Y-%m-%d"
                )

            except ValueError:

                # Try the next supported format
                # 尝试下一种支持的日期格式
                continue

        # Reject the input if all formats fail
        # 如果所有格式都无法解析则拒绝输入
        raise ValueError(
            "Invalid date. Use YYYY-MM-DD or DD-MM-YYYY."
        )

    # ==============================================
    # 5. Search by Date
    # 5. 根据购买日期查询
    # ==============================================

    def search_by_date(self, transaction_date):

        # Validate and normalise the input date
        # 验证并标准化输入日期
        transaction_date = self.normalise_date(
            transaction_date
        )

        # Create a database cursor
        # 创建数据库游标
        cursor = self.connection.cursor()

        try:

            # Retrieve purchase records for the selected date
            # 查询指定日期的商品购买记录
            cursor.execute("""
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

                WHERE transactions.transaction_date = ?

                ORDER BY
                    members.member_id,
                    basket_items.record_id
            """, (transaction_date,))

            # Retrieve all matching records
            # 获取所有符合条件的记录
            records = cursor.fetchall()

            return records

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()

    # ==============================================
    # 6. Search by Date Range
    # 6. 根据日期范围查询
    # ==============================================

    def search_by_date_range(self, start_date, end_date):

        # Validate and normalise both dates
        # 验证并标准化起始日期和结束日期
        start_date = self.normalise_date(start_date)

        end_date = self.normalise_date(end_date)

        # Check whether the date range is valid
        # 检查日期范围是否有效
        if start_date > end_date:

            raise ValueError(
                "Start date cannot be later than end date."
            )

        # Create a database cursor
        # 创建数据库游标
        cursor = self.connection.cursor()

        try:

            # Retrieve purchase records within the date range
            # 查询指定日期范围内的商品购买记录
            cursor.execute("""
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

                WHERE transactions.transaction_date
                BETWEEN ? AND ?

                ORDER BY
                    transactions.transaction_date,
                    members.member_id,
                    basket_items.record_id
            """, (start_date, end_date))

            # Retrieve all matching records
            # 获取所有符合条件的记录
            records = cursor.fetchall()

            return records

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()


    # ==============================================
    # 7. Multiple Criteria Filtering
    # 7. 多条件组合筛选
    # ==============================================


    def filter_records(
        self,
        member_id=None,
        item_name=None,
        start_date=None,
        end_date=None,
        exact_match=True
    ):

        # Create lists for conditions and parameters
        # 创建列表保存查询条件及对应参数
        conditions = []
        parameters = []

        # ------------------------------------------
        # Step 1: Member Filter
        # 步骤1：会员编号筛选
        # ------------------------------------------

        if member_id is not None:

            # Validate the member ID
            # 验证会员编号
            if type(member_id) is not int:
                raise ValueError(
                    "Member ID must be an integer."
                )

            if member_id <= 0:
                raise ValueError(
                    "Member ID must be greater than zero."
                )

            # Add the member search condition
            # 添加会员查询条件
            conditions.append(
                "members.member_id = ?"
            )

            parameters.append(member_id)

        # ------------------------------------------
        # Step 2: Item Filter
        # 步骤2：商品名称筛选
        # ------------------------------------------

        if type(exact_match) is not bool:
            raise ValueError(
                "Exact match must be a boolean."
            )

        if item_name is not None:

            # Validate the item name
            # 验证商品名称
            if not isinstance(item_name, str):
                raise ValueError(
                    "Item name must be a string."
                )

            # Standardise the item name
            # 标准化商品名称
            item_name = " ".join(
                item_name.lower().split()
            )

            if not item_name:
                raise ValueError(
                    "Item name cannot be empty."
                )

            if exact_match:

                # Add an exact search condition
                # 添加精确查询条件
                conditions.append(
                    "items.item_name = ?"
                )

                parameters.append(item_name)

            else:

                # Escape special wildcard characters
                # 转义特殊通配符
                keyword = item_name.replace("\\", "\\\\")
                keyword = keyword.replace("%", "\\%")
                keyword = keyword.replace("_", "\\_")

                # Add a partial search condition
                # 添加模糊查询条件
                conditions.append(
                    "items.item_name LIKE ? ESCAPE '\\'"
                )

                parameters.append(
                    "%" + keyword + "%"
                )

        # ------------------------------------------
        # Step 3: Date Filter
        # 步骤3：日期筛选
        # ------------------------------------------

        # Validate and normalise the dates
        # 验证并标准化日期
        if start_date is not None:

            start_date = self.normalise_date(
                start_date
            )

        if end_date is not None:

            end_date = self.normalise_date(
                end_date
            )

        # Validate the date range
        # 验证日期范围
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
        # Step 4: Build the SQL Query
        # 步骤4：构建SQL查询语句
        # ------------------------------------------

        query = """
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

        # Combine all selected filter conditions
        # 组合所有已选择的筛选条件
        if conditions:

            query += " WHERE "

            query += " AND ".join(conditions)

        # Sort the query results
        # 对查询结果进行排序
        query += """
            ORDER BY
                transactions.transaction_date,
                members.member_id,
                basket_items.record_id
        """

        # ------------------------------------------
        # Step 5: Execute the SQL Query
        # 步骤5：执行SQL查询
        # ------------------------------------------

        cursor = self.connection.cursor()

        try:

            # Execute the parameterised query
            # 执行参数化查询
            cursor.execute(
                query,
                tuple(parameters)
            )

            # Retrieve matching purchase records
            # 获取符合条件的商品购买记录
            records = cursor.fetchall()

            return records

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()


