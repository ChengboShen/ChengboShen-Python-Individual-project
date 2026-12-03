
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


    # ==============================================
    # 12. Add Purchase Record
    # 12. 新增商品购买记录
    # ==============================================

    def add_record(
        self,
        member_id,
        transaction_date,
        item_name
    ):

        # ------------------------------------------
        # Step 1: Validate Input
        # 步骤1：验证输入
        # ------------------------------------------

        member_id = self._validate_member_id(
            member_id
        )

        transaction_date = self.normalise_date(
            transaction_date
        )

        item_name = self._normalise_item_name(
            item_name
        )

        # Create the basket ID
        # 创建购物篮编号
        basket_id = (
            str(member_id) + "_" + transaction_date
        )

        # Prevent interference with another transaction
        # 防止影响其他尚未完成的数据库事务
        if self.connection.in_transaction:

            raise RuntimeError(
                "Another database transaction is active."
            )

        cursor = self.connection.cursor()

        try:

            # Start a database transaction
            # 开始数据库事务
            cursor.execute("BEGIN IMMEDIATE")

            # --------------------------------------
            # Step 2: Check or Create Member
            # 步骤2：检查或创建会员
            # --------------------------------------

            cursor.execute("""
                SELECT member_id
                FROM members
                WHERE member_id = ?
            """, (member_id,))

            member = cursor.fetchone()

            if member is None:

                cursor.execute("""
                    INSERT INTO members (
                        member_id
                    )
                    VALUES (?)
                """, (member_id,))

            # --------------------------------------
            # Step 3: Check or Create Item
            # 步骤3：检查或创建商品
            # --------------------------------------

            cursor.execute("""
                SELECT item_id
                FROM items
                WHERE item_name = ?
            """, (item_name,))

            item = cursor.fetchone()

            if item is None:

                cursor.execute("""
                    INSERT INTO items (
                        item_name
                    )
                    VALUES (?)
                """, (item_name,))

                # Obtain the newly generated item ID
                # 获取新生成的商品编号
                item_id = cursor.lastrowid

            else:

                # Use the existing item ID
                # 使用已存在的商品编号
                item_id = item[0]

            # --------------------------------------
            # Step 4: Check or Create Basket
            # 步骤4：检查或创建购物篮
            # --------------------------------------

            cursor.execute("""
                SELECT basket_id
                FROM transactions
                WHERE basket_id = ?
            """, (basket_id,))

            basket = cursor.fetchone()

            if basket is None:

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

            # --------------------------------------
            # Step 5: Add Purchase Record
            # 步骤5：新增商品购买记录
            # --------------------------------------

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

            # Obtain the new purchase record ID
            # 获取新增购买记录的编号
            record_id = cursor.lastrowid

            # --------------------------------------
            # Step 6: Commit Transaction
            # 步骤6：提交事务
            # --------------------------------------

            self.connection.commit()

            return record_id

        except Exception:

            # Roll back all changes if an error occurs
            # 如果发生异常，撤销本次全部修改
            self.connection.rollback()

            raise

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()



    # ==============================================
    # 13. Update Purchase Record
    # 13. 修改商品购买记录
    # ==============================================

    def update_record(
        self,
        record_id,
        member_id,
        transaction_date,
        item_name
    ):

        # ------------------------------------------
        # Step 1: Validate Input
        # 步骤1：验证输入
        # ------------------------------------------

        if type(record_id) is not int:

            raise ValueError(
                "Record ID must be an integer."
            )

        if record_id <= 0:

            raise ValueError(
                "Record ID must be greater than zero."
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

        # Create the target basket ID
        # 创建目标购物篮编号
        new_basket_id = (
            str(member_id) + "_" + transaction_date
        )

        # Check whether another transaction is active
        # 检查是否存在其他未完成的事务
        if self.connection.in_transaction:

            raise RuntimeError(
                "Another database transaction is active."
            )

        cursor = self.connection.cursor()

        try:

            # Start a database transaction
            # 开始数据库事务
            cursor.execute("BEGIN IMMEDIATE")

            # --------------------------------------
            # Step 2: Find the Original Record
            # 步骤2：查找原始购买记录
            # --------------------------------------

            cursor.execute("""
                SELECT basket_id
                FROM basket_items
                WHERE record_id = ?
            """, (record_id,))

            original_record = cursor.fetchone()

            if original_record is None:

                raise ValueError(
                    "Purchase record does not exist."
                )

            old_basket_id = original_record[0]

            # --------------------------------------
            # Step 3: Check or Create Member
            # 步骤3：检查或创建会员
            # --------------------------------------

            cursor.execute("""
                SELECT member_id
                FROM members
                WHERE member_id = ?
            """, (member_id,))

            member = cursor.fetchone()

            if member is None:

                cursor.execute("""
                    INSERT INTO members (
                        member_id
                    )
                    VALUES (?)
                """, (member_id,))

            # --------------------------------------
            # Step 4: Check or Create Item
            # 步骤4：检查或创建商品
            # --------------------------------------

            cursor.execute("""
                SELECT item_id
                FROM items
                WHERE item_name = ?
            """, (item_name,))

            item = cursor.fetchone()

            if item is None:

                cursor.execute("""
                    INSERT INTO items (
                        item_name
                    )
                    VALUES (?)
                """, (item_name,))

                item_id = cursor.lastrowid

            else:

                item_id = item[0]

            # --------------------------------------
            # Step 5: Check or Create Target Basket
            # 步骤5：检查或创建目标购物篮
            # --------------------------------------

            cursor.execute("""
                SELECT basket_id
                FROM transactions
                WHERE basket_id = ?
            """, (new_basket_id,))

            basket = cursor.fetchone()

            if basket is None:

                cursor.execute("""
                    INSERT INTO transactions (
                        basket_id,
                        member_id,
                        transaction_date
                    )
                    VALUES (?, ?, ?)
                """, (
                    new_basket_id,
                    member_id,
                    transaction_date
                ))

            # --------------------------------------
            # Step 6: Update Purchase Record
            # 步骤6：修改商品购买记录
            # --------------------------------------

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

            # --------------------------------------
            # Step 7: Remove Empty Original Basket
            # 步骤7：删除原来的空购物篮
            # --------------------------------------

            if old_basket_id != new_basket_id:

                # Count the records in the original basket
                # 统计原购物篮中的剩余购买记录
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM basket_items
                    WHERE basket_id = ?
                """, (old_basket_id,))

                remaining_records = cursor.fetchone()[0]

                # Remove the basket only when it is empty
                # 仅在购物篮为空时将其删除
                if remaining_records == 0:

                    cursor.execute("""
                        DELETE FROM transactions
                        WHERE basket_id = ?
                    """, (old_basket_id,))

            # --------------------------------------
            # Step 8: Commit Transaction
            # 步骤8：提交数据库事务
            # --------------------------------------

            self.connection.commit()

            return record_id

        except Exception:

            # Roll back all changes if an error occurs
            # 如果发生异常，撤销本次全部修改
            self.connection.rollback()

            raise

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()



    # ==============================================
    # 14. Delete Purchase Record
    # 14. 删除商品购买记录
    # ==============================================

    def delete_record(self, record_id):

        # ------------------------------------------
        # Step 1: Validate Record ID
        # 步骤1：验证购买记录编号
        # ------------------------------------------

        if type(record_id) is not int:

            raise ValueError(
                "Record ID must be an integer."
            )

        if record_id <= 0:

            raise ValueError(
                "Record ID must be greater than zero."
            )

        # Check for an active database transaction
        # 检查是否存在未完成的数据库事务
        if self.connection.in_transaction:

            raise RuntimeError(
                "Another database transaction is active."
            )

        cursor = self.connection.cursor()

        try:

            # Start a database transaction
            # 开始数据库事务
            cursor.execute("BEGIN IMMEDIATE")

            # --------------------------------------
            # Step 2: Find the Purchase Record
            # 步骤2：查找购买记录
            # --------------------------------------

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

            basket_id = record[0]

            # --------------------------------------
            # Step 3: Delete Purchase Record
            # 步骤3：删除指定购买记录
            # --------------------------------------

            cursor.execute("""
                DELETE FROM basket_items
                WHERE record_id = ?
            """, (record_id,))

            # --------------------------------------
            # Step 4: Check Remaining Records
            # 步骤4：检查购物篮中的剩余记录
            # --------------------------------------

            cursor.execute("""
                SELECT COUNT(*)
                FROM basket_items
                WHERE basket_id = ?
            """, (basket_id,))

            remaining_records = cursor.fetchone()[0]

            # --------------------------------------
            # Step 5: Remove Empty Basket
            # 步骤5：删除空购物篮
            # --------------------------------------

            if remaining_records == 0:

                cursor.execute("""
                    DELETE FROM transactions
                    WHERE basket_id = ?
                """, (basket_id,))

            # --------------------------------------
            # Step 6: Commit Transaction
            # 步骤6：提交数据库事务
            # --------------------------------------

            self.connection.commit()

            return record_id

        except Exception:

            # Roll back all changes if an error occurs
            # 如果发生异常，撤销本次全部修改
            self.connection.rollback()

            raise

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()

