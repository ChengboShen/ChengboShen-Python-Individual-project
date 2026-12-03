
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
# 2. Update Record Tests
# 2. 修改记录测试
# ==================================================

def test_update_record(repository):

    print("\n========== Update Record Tests ==========")

    # Prepare independent purchase records
    # 准备专门用于修改功能的购买记录
    record_id = repository.add_record(
        6001,
        "2026-12-03",
        "apple"
    )

    other_id = repository.add_record(
        6001,
        "2026-12-03",
        "bread"
    )

    target_id = repository.add_record(
        6002,
        "2026-12-04",
        "whole milk"
    )

    # ==============================================
    # Test 1: Update Item Name
    # 测试1：修改商品名称
    # ==============================================

    print("\n--- Test 1: Update Item Name ---")

    before = get_table_counts(
        repository.connection
    )

    updated_id = repository.update_record(
        record_id,
        6001,
        "2026-12-03",
        "bread"
    )

    records = repository.get_all_records()

    expected_record = (
        record_id,
        "6001_2026-12-03",
        6001,
        "2026-12-03",
        "bread"
    )

    after = get_table_counts(
        repository.connection
    )

    print("Updated record:", expected_record)

    check_result(
        updated_id == record_id
        and expected_record in records
        and before == after,
        "Update item name test"
    )

    # ==============================================
    # Test 2: Update Transaction Date
    # 测试2：修改购买日期
    # ==============================================

    print("\n--- Test 2: Update Transaction Date ---")

    before = get_table_counts(
        repository.connection
    )

    repository.update_record(
        record_id,
        6001,
        "2026-12-05",
        "bread"
    )

    records = repository.get_all_records()

    after = get_table_counts(
        repository.connection
    )

    expected_record = (
        record_id,
        "6001_2026-12-05",
        6001,
        "2026-12-05",
        "bread"
    )

    other_record = (
        other_id,
        "6001_2026-12-03",
        6001,
        "2026-12-03",
        "bread"
    )

    check_result(
        expected_record in records
        and other_record in records
        and after["transactions"]
        == before["transactions"] + 1
        and after["basket_items"]
        == before["basket_items"],
        "Update transaction date test"
    )

    # ==============================================
    # Test 3: Move Record to Existing Basket
    # 测试3：将购买记录移动至已有购物篮
    # ==============================================

    print("\n--- Test 3: Move to Existing Basket ---")

    before = get_table_counts(
        repository.connection
    )

    repository.update_record(
        record_id,
        6002,
        "2026-12-04",
        "bread"
    )

    records = repository.get_all_records()

    expected_record = (
        record_id,
        "6002_2026-12-04",
        6002,
        "2026-12-04",
        "bread"
    )

    target_record = (
        target_id,
        "6002_2026-12-04",
        6002,
        "2026-12-04",
        "whole milk"
    )

    after = get_table_counts(
        repository.connection
    )

    old_records = repository.filter_records(
        member_id=6001,
        start_date="2026-12-05",
        end_date="2026-12-05"
    )

    print("Old basket records:", len(old_records))

    check_result(
        expected_record in records
        and target_record in records
        and len(old_records) == 0
        and after["transactions"]
        == before["transactions"] - 1
        and after["basket_items"]
        == before["basket_items"],
        "Move to existing basket test"
    )

    # ==============================================
    # Test 4: New Member, Item and Basket
    # 测试4：修改为新会员、新商品和新购物篮
    # ==============================================

    print("\n--- Test 4: Update to New Values ---")

    before = get_table_counts(
        repository.connection
    )

    repository.update_record(
        record_id,
        6003,
        "2026-12-06",
        "orange"
    )

    records = repository.get_all_records()

    expected_record = (
        record_id,
        "6003_2026-12-06",
        6003,
        "2026-12-06",
        "orange"
    )

    after = get_table_counts(
        repository.connection
    )

    check_result(
        expected_record in records
        and after["members"]
        == before["members"] + 1
        and after["items"]
        == before["items"] + 1
        and after["transactions"]
        == before["transactions"] + 1
        and after["basket_items"]
        == before["basket_items"],
        "Update to new values test"
    )

    # ==============================================
    # Test 5: Input Standardisation
    # 测试5：输入标准化
    # ==============================================

    print("\n--- Test 5: Input Standardisation ---")

    before = get_table_counts(
        repository.connection
    )

    before_records = repository.get_all_records()

    repository.update_record(
        record_id,
        6003,
        "06-12-2026",
        "  ORANGE  "
    )

    after = get_table_counts(
        repository.connection
    )

    after_records = repository.get_all_records()

    check_result(
        before == after
        and before_records == after_records,
        "Update input standardisation test"
    )

    # ==============================================
    # Test 6: Update with Identical Values
    # 测试6：使用相同数据进行修改
    # ==============================================

    print("\n--- Test 6: Identical Values ---")

    before = get_table_counts(
        repository.connection
    )

    before_records = repository.get_all_records()

    updated_id = repository.update_record(
        record_id,
        6003,
        "2026-12-06",
        "orange"
    )

    after = get_table_counts(
        repository.connection
    )

    after_records = repository.get_all_records()

    check_result(
        updated_id == record_id
        and before == after
        and before_records == after_records,
        "Identical values update test"
    )

    # ==============================================
    # Test 7: Invalid Inputs
    # 测试7：无效输入
    # ==============================================

    print("\n--- Test 7: Invalid Inputs ---")

    missing_id = max(
        record[0]
        for record in repository.get_all_records()
    ) + 1

    invalid_cases = [
        (
            "Non-existing record",
            missing_id,
            6004,
            "2026-12-06",
            "test product"
        ),
        (
            "Invalid record ID",
            -1,
            6003,
            "2026-12-06",
            "orange"
        ),
        (
            "Invalid record ID type",
            "1",
            6003,
            "2026-12-06",
            "orange"
        ),
        (
            "Invalid member ID",
            record_id,
            -1,
            "2026-12-06",
            "orange"
        ),
        (
            "Invalid date",
            record_id,
            6003,
            "2026-02-30",
            "orange"
        ),
        (
            "Invalid item name",
            record_id,
            6003,
            "2026-12-06",
            "   "
        )
    ]

    for case in invalid_cases:

        test_name = case[0]

        before = get_table_counts(
            repository.connection
        )

        before_records = repository.get_all_records()

        try:

            repository.update_record(
                case[1],
                case[2],
                case[3],
                case[4]
            )

        except ValueError as error:

            print("Validation message:", error)

        else:

            raise RuntimeError(
                test_name + " test failed."
            )

        after = get_table_counts(
            repository.connection
        )

        after_records = repository.get_all_records()

        check_result(
            before == after
            and before_records == after_records
            and not repository.connection.in_transaction,
            test_name + " test"
        )

    # ==============================================
    # Test 8: Transaction Rollback
    # 测试8：数据库事务回滚
    # ==============================================

    print("\n--- Test 8: Update Transaction Rollback ---")

    before = get_table_counts(
        repository.connection
    )

    before_records = repository.get_all_records()

    cursor = repository.connection.cursor()

    try:

        # Simulate a failure after the record is updated
        # 模拟购买记录修改后发生的数据库异常
        cursor.execute("""
            CREATE TEMP TRIGGER test_update_failure
            AFTER UPDATE ON basket_items
            BEGIN
                SELECT RAISE(
                    ABORT,
                    'Simulated update failure'
                );
            END;
        """)

        repository.connection.commit()

        try:

            repository.update_record(
                record_id,
                6004,
                "2026-12-07",
                "test product"
            )

        except sqlite3.IntegrityError as error:

            print("Simulated failure:", error)

        else:

            raise RuntimeError(
                "Update rollback test failed."
            )

    finally:

        cursor.execute("""
            DROP TRIGGER IF EXISTS test_update_failure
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
        "Update transaction rollback test"
    )

    # ==============================================
    # Test 9: Database Integrity
    # 测试9：数据库完整性
    # ==============================================

    print("\n--- Test 9: Database Integrity ---")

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
            "Update database integrity test"
        )

    finally:

        cursor.close()

    print("\nFinal table counts:")

    counts = get_table_counts(
        repository.connection
    )

    for table in counts:

        print(table + ":", counts[table])

    print("\nAll update record tests passed.")


# ==================================================
# 3. Delete Record Tests
# 3. 删除记录测试
# ==================================================

def test_delete_record(repository):

    print("\n========== Delete Record Tests ==========")

    # Prepare purchase records for deletion tests
    # 准备用于删除功能测试的购买记录
    first_id = repository.add_record(
        7001,
        "2026-12-03",
        "delete test product"
    )

    duplicate_id = repository.add_record(
        7001,
        "2026-12-03",
        "delete test product"
    )

    single_id = repository.add_record(
        7002,
        "2026-12-04",
        "whole milk"
    )

    # ==============================================
    # Test 1: Delete One Duplicate Record
    # 测试1：删除一条重复购买记录
    # ==============================================

    print("\n--- Test 1: Delete Duplicate Record ---")

    before = get_table_counts(
        repository.connection
    )

    before_records = repository.get_all_records()

    deleted_id = repository.delete_record(
        duplicate_id
    )

    after = get_table_counts(
        repository.connection
    )

    after_records = repository.get_all_records()

    # Calculate expected remaining records
    # 计算预期剩余购买记录
    expected_records = []

    for record in before_records:

        if record[0] != duplicate_id:

            expected_records.append(record)

    expected_remaining = (
        first_id,
        "7001_2026-12-03",
        7001,
        "2026-12-03",
        "delete test product"
    )

    print("Deleted record ID:", deleted_id)
    print("Remaining duplicate ID:", first_id)

    check_result(
        deleted_id == duplicate_id
        and after_records == expected_records
        and expected_remaining in after_records
        and after["basket_items"]
        == before["basket_items"] - 1
        and after["transactions"]
        == before["transactions"]
        and after["members"] == before["members"]
        and after["items"] == before["items"],
        "Delete duplicate record test"
    )

    # ==============================================
    # Test 2: Delete Last Record in Basket
    # 测试2：删除购物篮中的最后一条记录
    # ==============================================

    print("\n--- Test 2: Delete Last Basket Record ---")

    before = get_table_counts(
        repository.connection
    )

    before_records = repository.get_all_records()

    repository.delete_record(first_id)

    after = get_table_counts(
        repository.connection
    )

    after_records = repository.get_all_records()

    expected_records = []

    for record in before_records:

        if record[0] != first_id:

            expected_records.append(record)

    # Check whether the empty basket was removed
    # 检查空购物篮是否已经删除
    cursor = repository.connection.cursor()

    try:

        cursor.execute("""
            SELECT basket_id
            FROM transactions
            WHERE basket_id = ?
        """, ("7001_2026-12-03",))

        old_basket = cursor.fetchone()

    finally:

        cursor.close()

    print("Deleted record ID:", first_id)
    print("Original basket:", old_basket)

    check_result(
        after_records == expected_records
        and old_basket is None
        and after["transactions"]
        == before["transactions"] - 1
        and after["basket_items"]
        == before["basket_items"] - 1,
        "Empty basket cleanup test"
    )

    # ==============================================
    # Test 3: Preserve Members and Items
    # 测试3：保留会员及商品基础信息
    # ==============================================

    print("\n--- Test 3: Preserve Members and Items ---")

    cursor = repository.connection.cursor()

    try:

        cursor.execute("""
            SELECT member_id
            FROM members
            WHERE member_id = ?
        """, (7001,))

        member = cursor.fetchone()

        cursor.execute("""
            SELECT item_name
            FROM items
            WHERE item_name = ?
        """, ("delete test product",))

        item = cursor.fetchone()

    finally:

        cursor.close()

    print("Remaining member:", member)
    print("Remaining item:", item)

    check_result(
        member == (7001,)
        and item == ("delete test product",),
        "Member and item preservation test"
    )

    # ==============================================
    # Test 4: Non-existing Record
    # 测试4：不存在的购买记录
    # ==============================================

    print("\n--- Test 4: Non-existing Record ---")

    before = get_table_counts(
        repository.connection
    )

    before_records = repository.get_all_records()

    # Try deleting an already deleted record
    # 尝试再次删除已经删除的记录
    try:

        repository.delete_record(first_id)

    except ValueError as error:

        print("Validation message:", error)

    else:

        raise RuntimeError(
            "Non-existing record test failed."
        )

    after = get_table_counts(
        repository.connection
    )

    after_records = repository.get_all_records()

    check_result(
        before == after
        and before_records == after_records
        and not repository.connection.in_transaction,
        "Non-existing record test"
    )

    # ==============================================
    # Test 5: Invalid Record IDs
    # 测试5：无效购买记录编号
    # ==============================================

    print("\n--- Test 5: Invalid Record IDs ---")

    invalid_cases = [
        ("Negative record ID", -1),
        ("Zero record ID", 0),
        ("String record ID", "1"),
        ("Boolean record ID", True),
        ("Empty record ID", None)
    ]

    for case in invalid_cases:

        test_name = case[0]
        invalid_id = case[1]

        before = get_table_counts(
            repository.connection
        )

        before_records = repository.get_all_records()

        try:

            repository.delete_record(invalid_id)

        except ValueError as error:

            print("Validation message:", error)

        else:

            raise RuntimeError(
                test_name + " test failed."
            )

        after = get_table_counts(
            repository.connection
        )

        after_records = repository.get_all_records()

        check_result(
            before == after
            and before_records == after_records
            and not repository.connection.in_transaction,
            test_name + " test"
        )

    # ==============================================
    # Test 6: Transaction Rollback
    # 测试6：数据库事务回滚
    # ==============================================

    print("\n--- Test 6: Delete Transaction Rollback ---")

    before = get_table_counts(
        repository.connection
    )

    before_records = repository.get_all_records()

    cursor = repository.connection.cursor()

    try:

        # Simulate failure during empty basket cleanup
        # 模拟清理空购物篮时发生的数据库异常
        cursor.execute("""
            CREATE TEMP TRIGGER test_delete_failure
            BEFORE DELETE ON transactions
            BEGIN
                SELECT RAISE(
                    ABORT,
                    'Simulated delete failure'
                );
            END;
        """)

        repository.connection.commit()

        try:

            repository.delete_record(single_id)

        except sqlite3.IntegrityError as error:

            print("Simulated failure:", error)

            check_result(
                str(error) == "Simulated delete failure",
                "Expected database failure test"
            )

        else:

            raise RuntimeError(
                "Delete rollback test failed."
            )

        after = get_table_counts(
            repository.connection
        )

        after_records = repository.get_all_records()

        print("Before failed operation:", before)
        print("After failed operation:", after)

        check_result(
            before == after
            and before_records == after_records
            and not repository.connection.in_transaction,
            "Delete transaction rollback test"
        )

    finally:

        # Ensure no unfinished transaction remains
        # 确保没有未完成的事务
        if repository.connection.in_transaction:

            repository.connection.rollback()

        # Remove the temporary testing trigger
        # 删除临时测试触发器
        cursor.execute("""
            DROP TRIGGER IF EXISTS test_delete_failure
        """)

        repository.connection.commit()

        cursor.close()

    # ==============================================
    # Test 7: Delete After Rollback
    # 测试7：回滚后重新执行删除
    # ==============================================

    print("\n--- Test 7: Delete After Rollback ---")

    before = get_table_counts(
        repository.connection
    )

    before_records = repository.get_all_records()

    deleted_id = repository.delete_record(single_id)

    after = get_table_counts(
        repository.connection
    )

    after_records = repository.get_all_records()

    expected_records = []

    for record in before_records:

        if record[0] != single_id:

            expected_records.append(record)

    check_result(
        deleted_id == single_id
        and after_records == expected_records
        and after["basket_items"]
        == before["basket_items"] - 1
        and after["transactions"]
        == before["transactions"] - 1
        and after["members"] == before["members"]
        and after["items"] == before["items"],
        "Delete after rollback test"
    )

    # ==============================================
    # Test 8: Database Integrity
    # 测试8：数据库完整性
    # ==============================================

    print("\n--- Test 8: Database Integrity ---")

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
            "Delete database integrity test"
        )

    finally:

        cursor.close()

    print("\nFinal table counts:")

    counts = get_table_counts(
        repository.connection
    )

    for table in counts:

        print(table + ":", counts[table])

    check_result(
        counts == {
            "members": 7,
            "items": 5,
            "transactions": 6,
            "basket_items": 9
        },
        "Final database state test"
    )

    print("\nAll delete record tests passed.")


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

        # Execute update record tests
        # 执行修改记录测试
        test_update_record(repository)

        # Execute delete record tests
        # 执行删除记录测试
        test_delete_record(repository)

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
