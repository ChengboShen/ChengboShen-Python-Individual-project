import sqlite3
# ==================================================
# DatabaseManager Class
# 数据库管理类
# ==================================================
class DatabaseManager:

    def __init__(self, db_path="supermarket.db"):

        # Initialise the database file path
        # 初始化数据库文件路径
        self.db_path = db_path

        # Initialise the database connection
        # 初始化数据库连接
        self.connection = None

    # ==============================================
     # 1. Database Connection
    # 1. 数据库连接
    # ==============================================

    def connect(self):

        try:

            # Connect to the SQLite database
            # 连接SQLite数据库
            self.connection = sqlite3.connect(
                self.db_path
            )

            # Enable foreign key constraints
            # 启用外键约束
            self.connection.execute(
                "PRAGMA foreign_keys = ON"
            )

            print("\nDatabase connected successfully.")
            print("Database path:", self.db_path)

            return self.connection

        except sqlite3.Error as error:

            # Handle database connection errors
            # 处理数据库连接异常
            print(f"Database connection error: {error}")

            self.close()
            raise

    # ==============================================
    # 2. Create Database Tables
    # 2. 创建数据库表
    # ==============================================

    def create_tables(self):

        # Check whether the database is connected
        # 检查数据库是否已经连接
        if self.connection is None:
            raise RuntimeError(
                "Database is not connected."
            )

        # Create a database cursor
        # 创建数据库游标
        cursor = self.connection.cursor()

        try:

            # Start a database transaction
            # 开启数据库事务
            cursor.execute("BEGIN")

            # --------------------------------------
            # Table 1: Members
            # 表1：会员表
            # --------------------------------------

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS members (
                    member_id INTEGER PRIMARY KEY,
                    CHECK (member_id > 0)
                )
            """)

            print("Members table is ready.")

            # --------------------------------------
            # Table 2: Items
            # 表2：商品表
            # --------------------------------------

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_name TEXT NOT NULL UNIQUE,
                    CHECK (length(trim(item_name)) > 0)
                )
            """)

            print("Items table is ready.")

            # --------------------------------------
            # Table 3: Transactions
            # 表3：交易表
            # --------------------------------------

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    basket_id TEXT PRIMARY KEY NOT NULL,
                    member_id INTEGER NOT NULL,
                    transaction_date TEXT NOT NULL,

                    UNIQUE (member_id, transaction_date),

                    FOREIGN KEY (member_id)
                        REFERENCES members(member_id),

                    CHECK (
                        basket_id = CAST(member_id AS TEXT)
                        || '_' || transaction_date
                    )
                )
            """)

            print("Transactions table is ready.")

            # --------------------------------------
            # Table 4: Basket Items
            # 表4：购物篮商品明细表
            # --------------------------------------

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS basket_items (
                    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    basket_id TEXT NOT NULL,
                    item_id INTEGER NOT NULL,

                    FOREIGN KEY (basket_id)
                        REFERENCES transactions(basket_id)
                        ON DELETE CASCADE,

                    FOREIGN KEY (item_id)
                        REFERENCES items(item_id)
                )
            """)

            print("Basket_items table is ready.")

            # Save database changes
            # 保存数据库修改
            self.connection.commit()

            print("\nAll database tables are ready.")

        except sqlite3.Error as error:

            # Roll back uncommitted database changes
            # 回滚尚未提交的数据库修改
            self.connection.rollback()

            print(f"Table creation error: {error}")

            raise

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()

    # ==============================================
    # 3. Verify Database Tables
    # 3. 验证数据库表
    # ==============================================

    def verify_tables(self):

        # Check the database connection
        # 检查数据库连接
        if self.connection is None:
            raise RuntimeError(
                "Database is not connected."
            )

        # Define the expected database tables
        # 定义预期存在的数据库表
        expected_tables = [
            "members",
            "items",
            "transactions",
            "basket_items"
        ]

        # Create a database cursor
        # 创建数据库游标
        cursor = self.connection.cursor()

        try:

            # Retrieve all user-created tables
            # 获取所有用户创建的数据表
            cursor.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)

            # Create a list to store table names
            # 创建列表存储数据表名称
            existing_tables = []

            print("\n========== Database Tables ==========")

            # Display and store existing table names
            # 显示并保存已存在的数据表名称
            for row in cursor:

                table_name = row[0]

                existing_tables.append(table_name)

                print(table_name)

            # Check whether all required tables exist
            # 检查所有必需的数据表是否存在
            for table_name in expected_tables:

                if table_name not in existing_tables:

                    raise ValueError(
                        f"Missing table: {table_name}"
                    )

            # Verify foreign key enforcement
            # 验证外键约束是否启用
            cursor.execute("PRAGMA foreign_keys")

            foreign_keys_enabled = cursor.fetchone()[0]

            if foreign_keys_enabled != 1:

                raise ValueError(
                    "Foreign key constraints are disabled."
                )

            print("\nAll required tables exist.")
            print("Foreign key constraints are enabled.")
            print("Database table verification passed.")

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()

    # ==============================================
    # 4. Create Database Indexes
    # 4. 创建数据库索引
    # ==============================================

    def create_indexes(self):

        # Check the database connection
        # 检查数据库连接
        if self.connection is None:
            raise RuntimeError(
                "Database is not connected."
            )

        # Create a database cursor
        # 创建数据库游标
        cursor = self.connection.cursor()

        try:

            # Start a database transaction
            # 开启数据库事务
            cursor.execute("BEGIN")

            # --------------------------------------
            # Index 1: Transaction Date
            # 索引1：交易日期
            # --------------------------------------

            # Improve date and date range searches
            # 提高日期及日期范围查询效率
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_transaction_date
                ON transactions(transaction_date)
            """)

            print("Transaction date index is ready.")

            # --------------------------------------
            # Index 2: Basket ID
            # 索引2：购物篮编号
            # --------------------------------------

            # Improve basket searches and table joins
            # 提高购物篮查询和数据表连接效率
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_basket_items_basket_id
                ON basket_items(basket_id)
            """)

            print("Basket ID index is ready.")

            # --------------------------------------
            # Index 3: Item ID
            # 索引3：商品编号
            # --------------------------------------

            # Improve item searches and table joins
            # 提高商品查询和数据表连接效率
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_basket_items_item_id
                ON basket_items(item_id)
            """)

            print("Item ID index is ready.")

            # Save database changes
            # 保存数据库修改
            self.connection.commit()

            print("\nAll database indexes are ready.")

        except sqlite3.Error as error:

            # Roll back changes if an error occurs
            # 如果发生错误则回滚数据库修改
            self.connection.rollback()

            print(f"Index creation error: {error}")

            raise

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()

    # ==============================================
    # 5. Verify Database Indexes
    # 5. 验证数据库索引
    # ==============================================

    def verify_indexes(self):

        # Check the database connection
        # 检查数据库连接
        if self.connection is None:
            raise RuntimeError(
                "Database is not connected."
            )

        # Define the expected indexes
        # 定义预期存在的索引
        expected_indexes = [
            "idx_transaction_date",
            "idx_basket_items_basket_id",
            "idx_basket_items_item_id"
        ]

        # Create a database cursor
        # 创建数据库游标
        cursor = self.connection.cursor()

        try:

            # Retrieve manually created database indexes
            # 获取手动创建的数据库索引
            cursor.execute("""
                SELECT name, tbl_name
                FROM sqlite_master
                WHERE type = 'index'
                AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)

            # Create a list to store index names
            # 创建列表存储索引名称
            existing_indexes = []

            print("\n========== Database Indexes ==========")

            # Display each index and its corresponding table
            # 显示每个索引及其对应的数据表
            for row in cursor:

                index_name = row[0]
                table_name = row[1]

                existing_indexes.append(index_name)

                print(
                    f"Index: {index_name} | Table: {table_name}"
                )

            # Check whether all required indexes exist
            # 检查所有必需的索引是否存在
            for index_name in expected_indexes:

                if index_name not in existing_indexes:

                    raise ValueError(
                        f"Missing index: {index_name}"
                    )

            print("\nAll required indexes exist.")
            print("Database index verification passed.")

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()

    # ==============================================
    # 6. Insert Cleaned Data
    # 6. 导入清洗后的数据
    # ==============================================

    def insert_data(self, df):

        # Check the database connection
        # 检查数据库连接
        if self.connection is None:
            raise RuntimeError("Database is not connected.")

        # Check whether the dataset is empty
        # 检查数据集是否为空
        if df.empty:
            raise ValueError("The cleaned dataset is empty.")

        # Create a database cursor
        # 创建数据库游标
        cursor = self.connection.cursor()

        try:

            # Start a database transaction
            # 开启数据库事务
            cursor.execute("BEGIN IMMEDIATE")

            # Check whether the database already contains data
            # 检查数据库是否已经包含数据
            cursor.execute("""
                SELECT
                    (SELECT COUNT(*) FROM members) +
                    (SELECT COUNT(*) FROM items) +
                    (SELECT COUNT(*) FROM transactions) +
                    (SELECT COUNT(*) FROM basket_items)
            """)

            existing_records = cursor.fetchone()[0]

            # Prevent accidental duplicate imports
            # 防止意外重复导入数据
            if existing_records > 0:

                self.connection.rollback()

                print("\nDatabase already contains data.")
                print("Initial data import skipped.")

                return False

            # --------------------------------------
            # Step 1: Insert Members
            # 步骤1：插入会员
            # --------------------------------------

            # Obtain unique member numbers
            # 获取不重复的会员编号
            members = df["Member_number"].unique()

            for member_id in members:

                # Insert each member
                # 插入每位会员
                cursor.execute("""
                    INSERT INTO members (member_id)
                    VALUES (?)
                """, (int(member_id),))

            print("\nMembers inserted:", len(members))

            # --------------------------------------
            # Step 2: Insert Items
            # 步骤2：插入商品
            # --------------------------------------

            # Obtain unique product names
            # 获取不重复的商品名称
            items = df["itemDescription"].unique()

            for item_name in items:

                # Insert each product
                # 插入每种商品
                cursor.execute("""
                    INSERT INTO items (item_name)
                    VALUES (?)
                """, (str(item_name),))

            print("Items inserted:", len(items))

            # --------------------------------------
            # Step 3: Insert Transactions
            # 步骤3：插入购物篮交易记录
            # --------------------------------------

            # Keep one representative row for each basket
            # 为每个购物篮保留一条代表记录
            transactions = df.drop_duplicates(
                subset=["Basket_ID"]
            )

            for index, row in transactions.iterrows():

                # Retrieve transaction information
                # 获取交易信息
                basket_id = str(row["Basket_ID"])

                member_id = int(row["Member_number"])

                transaction_date = row["Date"].strftime(
                    "%Y-%m-%d"
                )

                # Insert the basket record
                # 插入购物篮记录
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

            print("Transactions inserted:", len(transactions))

            # --------------------------------------
            # Step 4: Create an Item Dictionary
            # 步骤4：创建商品字典
            # --------------------------------------

            # Retrieve product IDs and names
            # 查询商品编号及名称
            cursor.execute("""
                SELECT item_id, item_name
                FROM items
            """)

            # Create an empty dictionary
            # 创建空字典
            item_dictionary = {}

            for row in cursor:

                item_id = row[0]
                item_name = row[1]

                # Store the product name and ID
                # 保存商品名称及对应编号
                item_dictionary[item_name] = item_id

            # --------------------------------------
            # Step 5: Insert Basket Items
            # 步骤5：插入购物篮商品明细
            # --------------------------------------

            for index, row in df.iterrows():

                # Retrieve the basket ID
                # 获取购物篮编号
                basket_id = str(row["Basket_ID"])

                # Retrieve the product name
                # 获取商品名称
                item_name = str(row["itemDescription"])

                # Find the corresponding product ID
                # 查找对应的商品编号
                item_id = item_dictionary[item_name]

                # Insert each purchase record
                # 插入每条商品购买记录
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

            print("Basket item records inserted:", len(df))

            # Save all inserted records
            # 保存所有插入的数据记录
            self.connection.commit()

            print("\nData imported successfully.")

            return True

        except Exception as error:

            # Roll back changes if an error occurs
            # 如果发生错误则回滚数据库修改
            self.connection.rollback()

            print(f"Data insertion error: {error}")

            raise

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()

    # ==============================================
    # 7. Database Integrity Verification
    # 7. 数据库完整性验证
    # ==============================================

    def verify_database(self, df):

        # Check the database connection
        # 检查数据库连接
        if self.connection is None:
            raise RuntimeError("Database is not connected.")

        # Create a database cursor
        # 创建数据库游标
        cursor = self.connection.cursor()

        try:

            print("\n========== Database Integrity Verification ==========")

            # ======================================
            # Step 1: Record Count Verification
            # 步骤1：记录数量验证
            # ======================================

            # Calculate expected record counts
            # 计算预期的数据记录数量
            expected_members = df["Member_number"].nunique()
            expected_items = df["itemDescription"].nunique()
            expected_baskets = df["Basket_ID"].nunique()
            expected_records = len(df)

            # Count actual members in the database
            # 统计数据库中的实际会员数量
            cursor.execute("""
                SELECT COUNT(*) FROM members
            """)

            actual_members = cursor.fetchone()[0]

            # Count actual products in the database
            # 统计数据库中的实际商品数量
            cursor.execute("""
                SELECT COUNT(*) FROM items
            """)

            actual_items = cursor.fetchone()[0]

            # Count actual baskets in the database
            # 统计数据库中的实际购物篮数量
            cursor.execute("""
                SELECT COUNT(*) FROM transactions
            """)

            actual_baskets = cursor.fetchone()[0]

            # Count actual purchase records
            # 统计实际商品购买记录数量
            cursor.execute("""
                SELECT COUNT(*) FROM basket_items
            """)

            actual_records = cursor.fetchone()[0]

            # Store expected and actual results in dictionaries
            # 使用字典保存预期结果及实际结果
            expected_counts = {
                "members": expected_members,
                "items": expected_items,
                "transactions": expected_baskets,
                "basket_items": expected_records
            }

            actual_counts = {
                "members": actual_members,
                "items": actual_items,
                "transactions": actual_baskets,
                "basket_items": actual_records
            }

            print("\n--- Record Count Verification ---")

            # Compare expected and actual record counts
            # 比较预期记录数量与实际记录数量
            for table_name in expected_counts:

                expected = expected_counts[table_name]
                actual = actual_counts[table_name]

                print(
                    f"{table_name}: "
                    f"Expected = {expected}, "
                    f"Actual = {actual}"
                )

                if expected != actual:

                    raise ValueError(
                        f"Record count mismatch in {table_name}."
                    )

            print("Record count verification passed.")

            # ======================================
            # Step 2: Foreign Key Integrity
            # 步骤2：外键完整性验证
            # ======================================

            # Check whether foreign key enforcement is enabled
            # 检查外键约束是否已启用
            cursor.execute("PRAGMA foreign_keys")

            if cursor.fetchone()[0] != 1:
                raise ValueError("Foreign keys are disabled.")

            # Check for foreign key violations
            # 检查是否存在违反外键约束的记录
            cursor.execute("PRAGMA foreign_key_check")

            foreign_key_errors = cursor.fetchall()

            print("\n--- Foreign Key Integrity ---")

            print(
                "Foreign key violations:",
                len(foreign_key_errors)
            )

            if foreign_key_errors:

                raise ValueError(
                    "Foreign key integrity verification failed."
                )

            print("Foreign key verification passed.")

            # ======================================
            # Step 3: Basket Completeness
            # 步骤3：购物篮完整性验证
            # ======================================

            # Identify baskets without purchase records
            # 查找没有商品购买记录的购物篮
            cursor.execute("""
                SELECT transactions.basket_id
                FROM transactions

                LEFT JOIN basket_items

                ON transactions.basket_id =
                   basket_items.basket_id

                WHERE basket_items.record_id IS NULL
            """)

            empty_baskets = cursor.fetchall()

            print("\n--- Basket Completeness ---")

            print("Empty baskets:", len(empty_baskets))

            if empty_baskets:

                raise ValueError(
                    "Empty baskets were found."
                )

            print("Basket completeness verification passed.")

            # ======================================
            # Step 4: Data Consistency
            # 步骤4：数据一致性验证
            # ======================================

            # Retrieve all purchase records using SQL joins
            # 使用SQL连接查询恢复所有商品购买记录
            cursor.execute("""
                SELECT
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
            """)

            # Store database records in a dictionary
            # 使用字典保存数据库中的购买记录及出现次数
            actual_data = {}

            for row in cursor:

                record = (row[0], row[1], row[2])

                if record in actual_data:

                    actual_data[record] += 1

                else:

                    actual_data[record] = 1

            # Store cleaned records in another dictionary
            # 使用另一个字典保存清洗后的购买记录及出现次数
            expected_data = {}

            for index, row in df.iterrows():

                member_id = int(row["Member_number"])

                transaction_date = row["Date"].strftime(
                    "%Y-%m-%d"
                )

                item_name = str(row["itemDescription"])

                record = (
                    member_id,
                    transaction_date,
                    item_name
                )

                if record in expected_data:

                    expected_data[record] += 1

                else:

                    expected_data[record] = 1

            print("\n--- Data Consistency ---")

            # Compare purchase records and their frequencies
            # 比较购买记录及其出现次数
            if expected_data != actual_data:

                raise ValueError(
                    "Database records do not match cleaned data."
                )

            print("Database records match cleaned data.")
            print("Data consistency verification passed.")

            # ======================================
            # Step 5: Duplicate Preservation
            # 步骤5：重复购买记录保留验证
            # ======================================

            # Calculate expected duplicate records
            # 计算预期的重复记录数量
            expected_duplicates = (
                len(df) - len(expected_data)
            )

            # Calculate actual duplicate records
            # 计算数据库中的实际重复记录数量
            actual_duplicates = (
                actual_records - len(actual_data)
            )

            print("\n--- Duplicate Preservation ---")

            print(
                "Expected duplicate records:",
                expected_duplicates
            )

            print(
                "Actual duplicate records:",
                actual_duplicates
            )

            # Check whether duplicate records are preserved
            # 检查重复购买记录是否被完整保留
            if expected_duplicates != actual_duplicates:

                raise ValueError(
                    "Duplicate record verification failed."
                )

            print("Duplicate preservation verification passed.")

            # ======================================
            # Final Verification Result
            # 最终验证结果
            # ======================================

            print("\nAll database integrity checks passed.")

            return True

        finally:

            # Close the database cursor
            # 关闭数据库游标
            cursor.close()

    # ==============================================
    # 8. Close Database Connection
    # 8. 关闭数据库连接
    # ==============================================

    def close(self):

        # Check whether a database connection exists
        # 检查数据库连接是否存在
        if self.connection is not None:

            # Close the database connection
            # 关闭数据库连接
            self.connection.close()

            # Reset the connection attribute
            # 重置数据库连接属性
            self.connection = None

            print("\nDatabase connection closed.")

    # ==================================================
    # Database Manager Test
    # 数据库管理类测试
    # ==================================================

if __name__ == "__main__":

    # Create a DatabaseManager object
    # 创建数据库管理对象
    db_manager = DatabaseManager()

    try:

        # Step 1: Connect to the database
        # 步骤1：连接数据库
        db_manager.connect()

        # Step 2: Create database tables
        # 步骤2：创建数据库表
        db_manager.create_tables()

        # Step 3: Verify database tables
        # 步骤3：验证数据库表
        db_manager.verify_tables()

        # Step 4: Create database indexes
        # 步骤4：创建数据库索引
        db_manager.create_indexes()

        # Step 5: Verify database indexes
        # 步骤5：验证数据库索引
        db_manager.verify_indexes()

    finally:

        # Step 6: Close the database connection
        # 步骤6：关闭数据库连接
        db_manager.close()
