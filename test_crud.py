
import sqlite3

from database_manager import DatabaseManager
from basket_repository import BasketRepository


# ==================================================
# Test Helper Functions
# 测试辅助函数
# ==================================================

def check_result(condition, test_name):

    if not condition:

        raise RuntimeError(
            test_name + " failed."
        )

    print(test_name + " passed.")


def get_table_counts(connection):

    # Retrieve the number of records in each table
    # 获取各个数据库表中的记录数量
    cursor = connection.cursor()

    counts = {}

    tables = [
        "members",
        "items",
        "transactions",
        "basket_items"
    ]

    try:

        for table in tables:

            cursor.execute(
                "SELECT COUNT(*) FROM " + table
            )

            counts[table] = cursor.fetchone()[0]

        return counts

    finally:

        cursor.close()


def check_invalid_input(
    repository,
    test_name,
    member_id,
    transaction_date,
    item_name
):

    # Record the database state before testing
    # 记录测试前的数据库状态
    before = get_table_counts(
        repository.connection
    )

    before_records = repository.get_all_records()

    try:

        repository.add_record(
            member_id,
            transaction_date,
            item_name
        )

    except ValueError as error:

        print("Validation message:", error)

    else:

        raise RuntimeError(
            test_name + " failed."
        )

    # Verify that invalid input did not change data
    # 验证无效输入没有改变数据库数据
    after = get_table_counts(
        repository.connection
    )

    after_records = repository.get_all_records()

    check_result(
        before == after
        and before_records == after_records,
        test_name
    )


# ==================================================
# 1. Add Record Tests
# 1. 新增记录测试
# ==================================================

def test_add_record(repository):

    print("\n========== Add Record Tests ==========")

    # ==============================================
    # Test 1: New Member, Item and Basket
    # 测试1：新会员、新商品和新购物篮
    # ==============================================

    print("\n--- Test 1: New Purchase Record ---")

    record_id = repository.add_record(
        5001,
        "2026-12-03",
        "whole milk"
    )

    records = repository.get_all_records()

    expected_record = (
        record_id,
        "5001_2026-12-03",
        5001,
        "2026-12-03",
        "whole milk"
    )

    print("New record ID:", record_id)
    print("Purchase records:", records)

    check_result(
        records == [expected_record],
        "New purchase record test"
    )

    counts = get_table_counts(
        repository.connection
    )

    check_result(
        counts == {
            "members": 1,
            "items": 1,
            "transactions": 1,
            "basket_items": 1
        },
        "New member, item and basket test"
    )

    # ==============================================
    # Test 2: Existing Member and Basket
    # 测试2：已存在的会员和购物篮
    # ==============================================

    print("\n--- Test 2: Existing Basket ---")

    repository.add_record(
        5001,
        "2026-12-03",
        "bread"
    )

    counts = get_table_counts(
        repository.connection
    )

    print("Table counts:", counts)

    check_result(
        counts == {
            "members": 1,
            "items": 2,
            "transactions": 1,
            "basket_items": 2
        },
        "Existing basket test"
    )

    # ==============================================
    # Test 3: Existing Item and New Member
    # 测试3：已有商品和新会员
    # ==============================================

    print("\n--- Test 3: Existing Item ---")

    repository.add_record(
        5002,
        "2026-12-03",
        "whole milk"
    )

    counts = get_table_counts(
        repository.connection
    )

    print("Table counts:", counts)

    check_result(
        counts == {
            "members": 2,
            "items": 2,
            "transactions": 2,
            "basket_items": 3
        },
        "Existing item test"
    )

    # ==============================================
    # Test 4: Duplicate Purchase Preservation
    # 测试4：保留重复购买记录
    # ==============================================

    print("\n--- Test 4: Duplicate Purchase ---")

    duplicate_id = repository.add_record(
        5001,
        "2026-12-03",
        "whole milk"
    )

    records = repository.filter_records(
        member_id=5001,
        item_name="whole milk",
        start_date="2026-12-03",
        end_date="2026-12-03"
    )

    print("Original record ID:", record_id)
    print("New record ID:", duplicate_id)
    print("Matching records:", len(records))

    check_result(
        len(records) == 2
        and duplicate_id != record_id,
        "Duplicate purchase preservation test"
    )

    # ==============================================
    # Test 5: Input Standardisation
    # 测试5：输入标准化
    # ==============================================

    print("\n--- Test 5: Input Standardisation ---")

    normalised_id = repository.add_record(
        5001,
        "03-12-2026",
        "  WHOLE   MILK  "
    )

    records = repository.filter_records(
        member_id=5001,
        item_name="whole milk",
        start_date="2026-12-03",
        end_date="2026-12-03"
    )

    expected_record = (
        normalised_id,
        "5001_2026-12-03",
        5001,
        "2026-12-03",
        "whole milk"
    )

    counts = get_table_counts(
        repository.connection
    )

    check_result(
        len(records) == 3
        and expected_record in records
        and counts["items"] == 2
        and counts["transactions"] == 2,
        "Input standardisation test"
    )

    # ==============================================
    # Test 6: Existing Member and New Date
    # 测试6：已有会员和新的购买日期
    # ==============================================

    print("\n--- Test 6: New Basket Date ---")

    repository.add_record(
        5001,
        "2026-12-04",
        "bread"
    )

    counts = get_table_counts(
        repository.connection
    )

    print("Table counts:", counts)

    check_result(
        counts == {
            "members": 2,
            "items": 2,
            "transactions": 3,
            "basket_items": 6
        },
        "New basket date test"
    )

    # ==============================================
    # Test 7: Invalid Member ID
    # 测试7：无效会员编号
    # ==============================================

    print("\n--- Test 7: Invalid Member ID ---")

    check_invalid_input(
        repository,
        "Invalid member ID test",
        -1,
        "2026-12-03",
        "whole milk"
    )

    # ==============================================
    # Test 8: Invalid Date
    # 测试8：无效日期
    # ==============================================

    print("\n--- Test 8: Invalid Date ---")

    check_invalid_input(
        repository,
        "Invalid date test",
        5003,
        "2026-02-30",
        "whole milk"
    )

    # ==============================================
    # Test 9: Invalid Item Name
    # 测试9：无效商品名称
    # ==============================================

    print("\n--- Test 9: Invalid Item Name ---")

    check_invalid_input(
        repository,
        "Invalid item name test",
        5003,
        "2026-12-03",
        "   "
    )

    # ==============================================
    # Test 10: Transaction Rollback
    # 测试10：数据库事务回滚
    # ==============================================

    print("\n--- Test 10: Transaction Rollback ---")

    before = get_table_counts(
        repository.connection
    )

    before_records = repository.get_all_records()

    cursor = repository.connection.cursor()

    try:

        # Create a temporary trigger to simulate failure
        # 创建临时触发器模拟数据库插入失败
        cursor.execute("""
            CREATE TEMP TRIGGER test_insert_failure
            BEFORE INSERT ON basket_items
            BEGIN
                SELECT RAISE(
                    ABORT,
                    'Simulated insert failure'
                );
            END;
        """)

        repository.connection.commit()

        try:

            repository.add_record(
                5003,
                "2026-12-05",
                "test product"
            )

        except sqlite3.IntegrityError as error:

            print("Simulated failure:", error)

        else:

            raise RuntimeError(
                "Rollback test failed."
            )

    finally:

        # Remove the temporary testing trigger
        # 删除临时测试触发器
        cursor.execute("""
            DROP TRIGGER IF EXISTS test_insert_failure
        """)

        repository.connection.commit()

        cursor.close()

    after = get_table_counts(
        repository.connection
    )

    after_records = repository.get_all_records()

    print("Before failed operation:", before)
    print("After failed operation:", after)

    check_result(
        before == after
        and before_records == after_records,
        "Transaction rollback test"
    )

    # ==============================================
    # Test 11: Database Integrity
    # 测试11：数据库完整性
    # ==============================================

    print("\n--- Test 11: Database Integrity ---")

    cursor = repository.connection.cursor()

    try:

        cursor.execute("PRAGMA foreign_key_check")

        violations = cursor.fetchall()

        cursor.execute("""
            SELECT COUNT(*)
            FROM transactions

            LEFT JOIN basket_items
            ON transactions.basket_id =
               basket_items.basket_id

            WHERE basket_items.record_id IS NULL
        """)

        empty_baskets = cursor.fetchone()[0]

        print("Foreign key violations:", len(violations))
        print("Empty baskets:", empty_baskets)

        check_result(
            len(violations) == 0
            and empty_baskets == 0,
            "Database integrity test"
        )

    finally:

        cursor.close()

    print("\nFinal table counts:")

    counts = get_table_counts(
        repository.connection
    )

    for table in counts:

        print(table + ":", counts[table])

    print("\nAll add record tests passed.")


# ==================================================
# Main Test Program
# 主测试程序
# ==================================================

def main():

    print("==========================================")
    print("CRUD Operation Testing")
    print("==========================================")

    # Create an independent test database
    # 创建独立的测试数据库
    db_manager = DatabaseManager(":memory:")

    try:

        db_manager.connect()

        db_manager.create_tables()

        db_manager.create_indexes()

        db_manager.verify_tables()

        repository = BasketRepository(
            db_manager.connection
        )

        # Execute add record tests
        # 执行新增记录测试
        test_add_record(repository)

        print("\n==========================================")
        print("All CRUD tests completed successfully.")
        print("==========================================")

    except (
        OSError,
        ValueError,
        RuntimeError,
        OverflowError,
        sqlite3.Error
    ) as error:

        print(f"\nTest error: {error}")

        return 1

    finally:

        db_manager.close()

    return 0


# Execute the test program
# 执行测试程序
if __name__ == "__main__":
    raise SystemExit(main())
