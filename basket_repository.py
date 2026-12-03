
from datetime import datetime


# ==================================================
# BasketRepository Class
# 购物篮数据访问类
# ==================================================

class BasketRepository:

    # Common SQL query
    # 公共SQL查询语句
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
    # Validate Member ID
    # 验证会员编号
    # --------------------------------------------------

    def _validate_member_id(self, member_id):

        if type(member_id) is not int:

            raise ValueError(
                "Member ID must be an integer."
            )

        if member_id <= 0:

            raise ValueError(
                "Member ID must be greater than zero."
            )

        return member_id

    # --------------------------------------------------
    # Validate Record ID
    # 验证购买记录编号
    # --------------------------------------------------

    def _validate_record_id(self, record_id):

        if type(record_id) is not int:

            raise ValueError(
                "Record ID must be an integer."
            )

        if record_id <= 0:

            raise ValueError(
                "Record ID must be greater than zero."
            )

        return record_id

    # --------------------------------------------------
    # Normalise Item Name
    # 商品名称标准化
    # --------------------------------------------------

    def _normalise_item_name(self, item_name):

        if not isinstance(item_name, str):

            raise ValueError(
                "Item name must be a string."
            )

        # Remove extra spaces and convert to lowercase
        # 删除多余空格并转换为小写
        item_name = " ".join(
            item_name.lower().split()
        )

        if not item_name:

            raise ValueError(
                "Item name cannot be empty."
            )

        return item_name

    # --------------------------------------------------
    # Normalise Date
    # 日期标准化
    # --------------------------------------------------

    def normalise_date(self, date_input):

        if not isinstance(date_input, str):

            raise ValueError(
                "Date must be a string."
            )

        date_input = date_input.strip()

        if not date_input:

            raise ValueError(
                "Date cannot be empty."
            )

        # Supported date formats
        # 支持的日期格式
        date_formats = [
            "%Y-%m-%d",
            "%d-%m-%Y"
        ]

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

    # --------------------------------------------------
    # Build Item Search Condition
    # 构建商品查询条件
    # --------------------------------------------------

    def _build_item_condition(
        self,
        item_name,
        exact_match=True
    ):

        item_name = self._normalise_item_name(
            item_name
        )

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

            # Escape SQL wildcard characters
            # 转义SQL通配符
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

    # --------------------------------------------------
    # Check Transaction State
    # 检查数据库事务状态
    # --------------------------------------------------

    def _check_transaction_state(self):

        if self.connection.in_transaction:

            raise RuntimeError(
                "Another database transaction is active."
            )

    # --------------------------------------------------
    # Get or Create Member
    # 获取或创建会员
    # --------------------------------------------------

    def _get_or_create_member(
        self,
        cursor,
        member_id
    ):

        # Check whether the member exists
        # 检查会员是否存在
        cursor.execute("""
            SELECT member_id
            FROM members
            WHERE member_id = ?
        """, (member_id,))

        member = cursor.fetchone()

        if member is None:

            # Create a new member
            # 创建新会员
            cursor.execute("""
                INSERT INTO members (
                    member_id
                )
                VALUES (?)
            """, (member_id,))

        return member_id

    # --------------------------------------------------
    # Get or Create Item
    # 获取或创建商品
    # --------------------------------------------------

    def _get_or_create_item(
        self,
        cursor,
        item_name
    ):

        # Check whether the item exists
        # 检查商品是否存在
        cursor.execute("""
            SELECT item_id
            FROM items
            WHERE item_name = ?
        """, (item_name,))

        item = cursor.fetchone()

        if item is None:

            # Create a new item
            # 创建新商品
            cursor.execute("""
                INSERT INTO items (
                    item_name
                )
                VALUES (?)
            """, (item_name,))

            item_id = cursor.lastrowid

        else:

            item_id = item[0]

        return item_id

    # --------------------------------------------------
    # Get or Create Basket
    # 获取或创建购物篮
    # --------------------------------------------------

    def _get_or_create_basket(
        self,
        cursor,
        member_id,
        transaction_date
    ):

        # Generate the basket ID
        # 生成购物篮编号
        basket_id = (
            str(member_id) + "_" + transaction_date
        )

        # Check whether the basket exists
        # 检查购物篮是否存在
        cursor.execute("""
            SELECT basket_id
            FROM transactions
            WHERE basket_id = ?
        """, (basket_id,))

        basket = cursor.fetchone()

        if basket is None:

            # Create a new basket
            # 创建新购物篮
            cursor.execute("""
                INSERT INTO transactions (
                    basket_id,
                    member_id,
                    transaction_date
                )
                VALUES (?, ?, ?)
            """, (
                basket_id,
                member_id,
                transaction_date
            ))

        return basket_id

    # --------------------------------------------------
    # Find Record Basket
    # 查找购买记录所属购物篮
    # --------------------------------------------------

    def _find_record_basket(
        self,
        cursor,
        record_id
    ):

        cursor.execute("""
            SELECT basket_id
            FROM basket_items
            WHERE record_id = ?
        """, (record_id,))

        record = cursor.fetchone()

        if record is None:

            raise ValueError(
                "Purchase record does not exist."
            )

        return record[0]

    # --------------------------------------------------
    # Remove Empty Basket
    # 删除空购物篮
    # --------------------------------------------------

    def _remove_empty_basket(
        self,
        cursor,
        basket_id
    ):

        # Count remaining purchase records
        # 统计剩余购买记录数量
        cursor.execute("""
            SELECT COUNT(*)
            FROM basket_items
            WHERE basket_id = ?
        """, (basket_id,))

        remaining_records = cursor.fetchone()[0]

        # Delete the basket only if it is empty
        # 仅在购物篮为空时删除
        if remaining_records == 0:

            cursor.execute("""
                DELETE FROM transactions
                WHERE basket_id = ?
            """, (basket_id,))

    # ==================================================
    # Part 2: Read Operations
    # 第二部分：查询操作
    # ==================================================

    # --------------------------------------------------
    # Retrieve All Purchase Records
    # 查询全部购买记录
    # --------------------------------------------------

    def get_all_records(self):

        query = self.BASE_QUERY + """
            ORDER BY basket_items.record_id
        """

        return self._execute_query(query)

    # --------------------------------------------------
    # Search by Member ID
    # 根据会员编号查询
    # --------------------------------------------------

    def search_by_member(self, member_id):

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

    # --------------------------------------------------
    # Search by Item Name
    # 根据商品名称查询
    # --------------------------------------------------

    def search_by_item(
        self,
        item_name,
        exact_match=True
    ):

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

    # --------------------------------------------------
    # Search by Date
    # 根据购买日期查询
    # --------------------------------------------------

    def search_by_date(self, transaction_date):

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

    # --------------------------------------------------
    # Search by Date Range
    # 根据日期范围查询
    # --------------------------------------------------

    def search_by_date_range(
        self,
        start_date,
        end_date
    ):

        start_date = self.normalise_date(
            start_date
        )

        end_date = self.normalise_date(
            end_date
        )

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

    # --------------------------------------------------
    # Multiple Criteria Filtering
    # 多条件组合筛选
    # --------------------------------------------------

    def filter_records(
        self,
        member_id=None,
        item_name=None,
        start_date=None,
        end_date=None,
        exact_match=True
    ):

        # Store SQL conditions and parameters
        # 保存SQL条件及参数
        conditions = []
        parameters = []

        # ----------------------------------------------
        # Member Filter
        # 会员筛选
        # ----------------------------------------------

        if member_id is not None:

            member_id = self._validate_member_id(
                member_id
            )

            conditions.append(
                "members.member_id = ?"
            )

            parameters.append(member_id)

        # ----------------------------------------------
        # Item Filter
        # 商品筛选
        # ----------------------------------------------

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

        # ----------------------------------------------
        # Date Filter
        # 日期筛选
        # ----------------------------------------------

        if start_date is not None:

            start_date = self.normalise_date(
                start_date
            )

        if end_date is not None:

            end_date = self.normalise_date(
                end_date
            )

        if start_date is not None and end_date is not None:

            if start_date > end_date:

                raise ValueError(
                    "Start date cannot be later than end date."
                )

        if start_date is not None:

            conditions.append(
                "transactions.transaction_date >= ?"
            )

            parameters.append(start_date)

        if end_date is not None:

            conditions.append(
                "transactions.transaction_date <= ?"
            )

            parameters.append(end_date)

        # ----------------------------------------------
        # Build SQL Query
        # 构建SQL查询
        # ----------------------------------------------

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

        return self._execute_query(
            query,
            tuple(parameters)
        )

    # ==================================================
    # Part 3: Create Operation
    # 第三部分：新增操作
    # ==================================================

    def add_record(
        self,
        member_id,
        transaction_date,
        item_name
    ):

        # Validate and normalise input
        # 验证并标准化输入
        member_id = self._validate_member_id(
            member_id
        )

        transaction_date = self.normalise_date(
            transaction_date
        )

        item_name = self._normalise_item_name(
            item_name
        )

        self._check_transaction_state()

        cursor = self.connection.cursor()

        try:

            # Start a database transaction
            # 开始数据库事务
            cursor.execute("BEGIN IMMEDIATE")

            # Get or create the member
            # 获取或创建会员
            self._get_or_create_member(
                cursor,
                member_id
            )

            # Get or create the item
            # 获取或创建商品
            item_id = self._get_or_create_item(
                cursor,
                item_name
            )

            # Get or create the basket
            # 获取或创建购物篮
            basket_id = self._get_or_create_basket(
                cursor,
                member_id,
                transaction_date
            )

            # Insert the purchase record
            # 插入购买记录
            cursor.execute("""
                INSERT INTO basket_items (
                    basket_id,
                    item_id
                )
                VALUES (?, ?)
            """, (
                basket_id,
                item_id
            ))

            record_id = cursor.lastrowid

            # Save all database changes
            # 保存所有数据库修改
            self.connection.commit()

            return record_id

        except Exception:

            # Roll back changes if an error occurs
            # 如果发生异常则撤销修改
            self.connection.rollback()

            raise

        finally:

            cursor.close()

    # ==================================================
    # Part 4: Update Operation
    # 第四部分：修改操作
    # ==================================================

    def update_record(
        self,
        record_id,
        member_id,
        transaction_date,
        item_name
    ):

        # Validate and normalise input
        # 验证并标准化输入
        record_id = self._validate_record_id(
            record_id
        )

        member_id = self._validate_member_id(
            member_id
        )

        transaction_date = self.normalise_date(
            transaction_date
        )

        item_name = self._normalise_item_name(
            item_name
        )

        self._check_transaction_state()

        cursor = self.connection.cursor()

        try:

            # Start a database transaction
            # 开始数据库事务
            cursor.execute("BEGIN IMMEDIATE")

            # Find the original basket
            # 查找原购物篮
            old_basket_id = self._find_record_basket(
                cursor,
                record_id
            )

            # Get or create the member
            # 获取或创建会员
            self._get_or_create_member(
                cursor,
                member_id
            )

            # Get or create the item
            # 获取或创建商品
            item_id = self._get_or_create_item(
                cursor,
                item_name
            )

            # Get or create the target basket
            # 获取或创建目标购物篮
            new_basket_id = self._get_or_create_basket(
                cursor,
                member_id,
                transaction_date
            )

            # Update the selected purchase record
            # 修改指定购买记录
            cursor.execute("""
                UPDATE basket_items

                SET basket_id = ?,
                    item_id = ?

                WHERE record_id = ?
            """, (
                new_basket_id,
                item_id,
                record_id
            ))

            # Remove the original basket if it is empty
            # 如果原购物篮为空则删除
            if old_basket_id != new_basket_id:

                self._remove_empty_basket(
                    cursor,
                    old_basket_id
                )

            # Save all database changes
            # 保存所有数据库修改
            self.connection.commit()

            return record_id

        except Exception:

            # Roll back changes if an error occurs
            # 如果发生异常则撤销修改
            self.connection.rollback()

            raise

        finally:

            cursor.close()

    # ==================================================
    # Part 5: Delete Operation
    # 第五部分：删除操作
    # ==================================================

    def delete_record(self, record_id):

        # Validate the record ID
        # 验证购买记录编号
        record_id = self._validate_record_id(
            record_id
        )

        self._check_transaction_state()

        cursor = self.connection.cursor()

        try:

            # Start a database transaction
            # 开始数据库事务
            cursor.execute("BEGIN IMMEDIATE")

            # Find the basket containing the record
            # 查找购买记录所属购物篮
            basket_id = self._find_record_basket(
                cursor,
                record_id
            )

            # Delete the selected purchase record
            # 删除指定购买记录
            cursor.execute("""
                DELETE FROM basket_items
                WHERE record_id = ?
            """, (record_id,))

            # Remove the basket if it becomes empty
            # 如果购物篮变空则删除
            self._remove_empty_basket(
                cursor,
                basket_id
            )

            # Save all database changes
            # 保存所有数据库修改
            self.connection.commit()

            return record_id

        except Exception:

            # Roll back changes if an error occurs
            # 如果发生异常则撤销修改
            self.connection.rollback()

            raise

        finally:

            cursor.close()
