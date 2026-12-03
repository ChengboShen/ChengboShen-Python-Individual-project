
import sqlite3
import pandas as pd

from data_loader import DataLoader
from data_cleaner import DataCleaner
from database_manager import DatabaseManager
from basket_repository import BasketRepository


# ==================================================
# Test Helper Functions
# 测试辅助函数
# ==================================================

def check_result(condition, test_name):

    # Check whether the test condition is true
    # 检查测试条件是否成立
    if not condition:

        raise RuntimeError(
            test_name + " failed."
        )

    print(test_name + " passed.")


def check_invalid_input(
    method,
    test_name,
    *args,
    **kwargs
):

    # Verify that invalid input raises an exception
    # 验证无效输入是否触发异常
    try:

        method(*args, **kwargs)

    except ValueError as error:

        print("Validation message:", error)
        print(test_name + " passed.")

    else:

        raise RuntimeError(
            test_name + " failed."
        )


def records_match(actual, expected):

    # Compare record contents regardless of order
    # 忽略排序差异，比较记录内容
    return sorted(actual) == sorted(expected)


# ==================================================
# 1. Retrieve All Records
# 1. 查询全部购买记录
# ==================================================

def test_get_all_records(repository, cleaned_data):

    print("\n========== Purchase Records Test ==========")

    records = repository.get_all_records()

    print("Expected records:", len(cleaned_data))
    print("Actual records:", len(records))

    check_result(
        len(records) == len(cleaned_data),
        "All records retrieval test"
    )

    print("\nFirst five purchase records:")

    for record in records[:5]:

        print(record)

    return records


# ==================================================
# 2. Member Search
# 2. 会员编号查询
# ==================================================

def test_member_search(repository, all_records):

    print("\n========== Member Search ==========")

    # ------------------------------------------
    # Test 1: Existing Member
    # 测试1：已存在的会员
    # ------------------------------------------

    member_id = 1808

    records = repository.search_by_member(
        member_id
    )

    expected = []

    for record in all_records:

        if record[2] == member_id:

            expected.append(record)

    print("Member ID:", member_id)
    print("Expected records:", len(expected))
    print("Actual records:", len(records))

    check_result(
        records_match(records, expected),
        "Existing member search test"
    )

    # ------------------------------------------
    # Test 2: Non-existing Member
    # 测试2：不存在的会员
    # ------------------------------------------

    missing_member = max(
        record[2] for record in all_records
    ) + 1

    records = repository.search_by_member(
        missing_member
    )

    check_result(
        len(records) == 0,
        "Non-existing member search test"
    )

    # ------------------------------------------
    # Test 3: Invalid Member ID
    # 测试3：无效会员编号
    # ------------------------------------------

    check_invalid_input(
        repository.search_by_member,
        "Invalid member ID test",
        -1
    )

    print("All member search tests passed.")


# ==================================================
# 3. Item Search
# 3. 商品名称查询
# ==================================================

def test_item_search(repository, all_records):

    print("\n========== Item Search ==========")

    # ------------------------------------------
    # Test 1: Exact Item Search
    # 测试1：精确商品查询
    # ------------------------------------------

    item_name = "whole milk"

    exact_records = repository.search_by_item(
        item_name,
        True
    )

    expected = []

    for record in all_records:

        if record[4] == item_name:

            expected.append(record)

    print("Item name:", item_name)
    print("Expected records:", len(expected))
    print("Actual records:", len(exact_records))

    check_result(
        records_match(exact_records, expected),
        "Exact item search test"
    )

    # ------------------------------------------
    # Test 2: Partial Item Search
    # 测试2：模糊商品查询
    # ------------------------------------------

    keyword = "milk"

    partial_records = repository.search_by_item(
        keyword,
        False
    )

    expected = []

    for record in all_records:

        if keyword in record[4]:

            expected.append(record)

    print("\nKeyword:", keyword)
    print("Expected records:", len(expected))
    print("Actual records:", len(partial_records))

    check_result(
        records_match(partial_records, expected),
        "Partial item search test"
    )

    # Display unique matching products
    # 显示符合条件的不重复商品
    matched_items = set()

    for record in partial_records:

        matched_items.add(record[4])

    print("\nMatching product names:")

    for item in sorted(matched_items):

        print(item)

    # ------------------------------------------
    # Test 3: Input Standardisation
    # 测试3：输入标准化
    # ------------------------------------------

    normalised_records = repository.search_by_item(
        "  WHOLE   MILK  "
    )

    check_result(
        normalised_records == exact_records,
        "Item standardisation test"
    )

    # ------------------------------------------
    # Test 4: Non-existing Item
    # 测试4：不存在的商品
    # ------------------------------------------

    records = repository.search_by_item(
        "non_existing_test_product"
    )

    check_result(
        len(records) == 0,
        "Non-existing item search test"
    )

    # ------------------------------------------
    # Test 5: Invalid Item Name
    # 测试5：无效商品名称
    # ------------------------------------------

    check_invalid_input(
        repository.search_by_item,
        "Invalid item name test",
        "   "
    )

    print("All item search tests passed.")


# ==================================================
# 4. Date Search
# 4. 单日日期查询
# ==================================================

def test_date_search(
    repository,
    all_records,
    cleaned_data
):

    print("\n========== Date Search ==========")

    # ------------------------------------------
    # Test 1: Existing Date
    # 测试1：存在购买记录的日期
    # ------------------------------------------

    test_date = "2015-07-21"

    date_records = repository.search_by_date(
        test_date
    )

    expected = []

    for record in all_records:

        if record[3] == test_date:

            expected.append(record)

    print("Transaction date:", test_date)
    print("Expected records:", len(expected))
    print("Actual records:", len(date_records))

    check_result(
        records_match(date_records, expected),
        "Existing date search test"
    )

    # ------------------------------------------
    # Test 2: Alternative Date Format
    # 测试2：另一种日期格式
    # ------------------------------------------

    alternative_records = repository.search_by_date(
        "21-07-2015"
    )

    check_result(
        alternative_records == date_records,
        "Alternative date format test"
    )

    # ------------------------------------------
    # Test 3: Date Without Records
    # 测试3：没有购买记录的日期
    # ------------------------------------------

    missing_date = (
        cleaned_data["Date"].max()
        + pd.Timedelta(days=1)
    ).strftime("%Y-%m-%d")

    records = repository.search_by_date(
        missing_date
    )

    check_result(
        len(records) == 0,
        "Empty date search test"
    )

    # ------------------------------------------
    # Test 4: Invalid Calendar Date
    # 测试4：无效日历日期
    # ------------------------------------------

    check_invalid_input(
        repository.search_by_date,
        "Invalid calendar date test",
        "2015-02-30"
    )

    # ------------------------------------------
    # Test 5: Invalid Date Format
    # 测试5：无效日期格式
    # ------------------------------------------

    check_invalid_input(
        repository.search_by_date,
        "Invalid date format test",
        "abc"
    )

    # ------------------------------------------
    # Test 6: Empty Date Input
    # 测试6：空日期输入
    # ------------------------------------------

    check_invalid_input(
        repository.search_by_date,
        "Empty date input test",
        ""
    )

    print("All date search tests passed.")


# ==================================================
# 5. Date Range Search
# 5. 日期范围查询
# ==================================================

def test_date_range_search(
    repository,
    all_records,
    cleaned_data
):

    print("\n========== Date Range Search ==========")

    # ------------------------------------------
    # Test 1: Valid Date Range
    # 测试1：有效日期范围
    # ------------------------------------------

    start_date = "2015-07-01"
    end_date = "2015-07-31"

    range_records = repository.search_by_date_range(
        start_date,
        end_date
    )

    expected = []

    for record in all_records:

        if start_date <= record[3] <= end_date:

            expected.append(record)

    print("Start date:", start_date)
    print("End date:", end_date)
    print("Expected records:", len(expected))
    print("Actual records:", len(range_records))

    check_result(
        records_match(range_records, expected),
        "Valid date range test"
    )

    # ------------------------------------------
    # Test 2: Same Start and End Date
    # 测试2：起始日期与结束日期相同
    # ------------------------------------------

    single_date = "2015-07-21"

    records = repository.search_by_date_range(
        single_date,
        single_date
    )

    expected = repository.search_by_date(
        single_date
    )

    check_result(
        records == expected,
        "Single-day date range test"
    )

    # ------------------------------------------
    # Test 3: Alternative Date Format
    # 测试3：另一种日期格式
    # ------------------------------------------

    alternative_range = repository.search_by_date_range(
        "01-07-2015",
        "31-07-2015"
    )

    check_result(
        alternative_range == range_records,
        "Alternative date range format test"
    )

    # ------------------------------------------
    # Test 4: Empty Date Range
    # 测试4：没有记录的日期范围
    # ------------------------------------------

    last_date = cleaned_data["Date"].max()

    empty_start = (
        last_date + pd.Timedelta(days=1)
    ).strftime("%Y-%m-%d")

    empty_end = (
        last_date + pd.Timedelta(days=30)
    ).strftime("%Y-%m-%d")

    records = repository.search_by_date_range(
        empty_start,
        empty_end
    )

    check_result(
        len(records) == 0,
        "Empty date range test"
    )

    # ------------------------------------------
    # Test 5: Reversed Date Range
    # 测试5：日期范围顺序错误
    # ------------------------------------------

    check_invalid_input(
        repository.search_by_date_range,
        "Reversed date range test",
        "2015-07-31",
        "2015-07-01"
    )

    # ------------------------------------------
    # Test 6: Invalid Date Input
    # 测试6：无效日期输入
    # ------------------------------------------

    check_invalid_input(
        repository.search_by_date_range,
        "Invalid date range input test",
        "2015-02-30",
        "2015-07-31"
    )

    print("All date range search tests passed.")


# ==================================================
# 6. Multiple Criteria Filtering
# 6. 多条件组合筛选
# ==================================================

def test_multiple_filters(repository, all_records):

    print("\n========== Multiple Criteria Filtering ==========")

    # ------------------------------------------
    # Test 1: No Filter Conditions
    # 测试1：不设置筛选条件
    # ------------------------------------------

    records = repository.filter_records()

    print("\nExpected records:", len(all_records))
    print("Actual records:", len(records))

    check_result(
        records_match(records, all_records),
        "No-filter test"
    )

    # ------------------------------------------
    # Test 2: Member and Item Filter
    # 测试2：会员与商品组合筛选
    # ------------------------------------------

    member_id = 1808
    item_name = "whole milk"

    records = repository.filter_records(
        member_id=member_id,
        item_name=item_name
    )

    expected = []

    for record in all_records:

        if record[2] == member_id:

            if record[4] == item_name:

                expected.append(record)

    print("\nMember and item filter")
    print("Expected records:", len(expected))
    print("Actual records:", len(records))

    check_result(
        records_match(records, expected),
        "Member and item filter test"
    )

    # ------------------------------------------
    # Test 3: Item and Date Range Filter
    # 测试3：商品与日期范围组合筛选
    # ------------------------------------------

    start_date = "2015-07-01"
    end_date = "2015-07-31"

    records = repository.filter_records(
        item_name=item_name,
        start_date=start_date,
        end_date=end_date
    )

    expected = []

    for record in all_records:

        if record[4] == item_name:

            if start_date <= record[3] <= end_date:

                expected.append(record)

    print("\nItem and date range filter")
    print("Expected records:", len(expected))
    print("Actual records:", len(records))

    check_result(
        records_match(records, expected),
        "Item and date range filter test"
    )

    # ------------------------------------------
    # Test 4: All Filter Conditions
    # 测试4：全部筛选条件
    # ------------------------------------------

    keyword = "milk"
    start_date = "2014-01-01"
    end_date = "2015-12-31"

    records = repository.filter_records(
        member_id=member_id,
        item_name=keyword,
        start_date=start_date,
        end_date=end_date,
        exact_match=False
    )

    expected = []

    for record in all_records:

        if record[2] == member_id:

            if keyword in record[4]:

                if start_date <= record[3] <= end_date:

                    expected.append(record)

    print("\nAll filter conditions")
    print("Expected records:", len(expected))
    print("Actual records:", len(records))

    check_result(
        records_match(records, expected),
        "Combined filter test"
    )

    # ------------------------------------------
    # Test 5: Start Date Only
    # 测试5：仅使用起始日期
    # ------------------------------------------

    start_date = "2015-07-01"

    records = repository.filter_records(
        start_date=start_date
    )

    expected = []

    for record in all_records:

        if record[3] >= start_date:

            expected.append(record)

    print("\nStart date only")
    print("Expected records:", len(expected))
    print("Actual records:", len(records))

    check_result(
        records_match(records, expected),
        "Start date filter test"
    )

    # ------------------------------------------
    # Test 6: End Date Only
    # 测试6：仅使用结束日期
    # ------------------------------------------

    end_date = "2015-07-31"

    records = repository.filter_records(
        end_date=end_date
    )

    expected = []

    for record in all_records:

        if record[3] <= end_date:

            expected.append(record)

    print("\nEnd date only")
    print("Expected records:", len(expected))
    print("Actual records:", len(records))

    check_result(
        records_match(records, expected),
        "End date filter test"
    )

    # ------------------------------------------
    # Test 7: No Matching Records
    # 测试7：没有符合条件的记录
    # ------------------------------------------

    missing_member = max(
        record[2] for record in all_records
    ) + 1

    records = repository.filter_records(
        member_id=missing_member,
        item_name="whole milk"
    )

    check_result(
        len(records) == 0,
        "Empty filter result test"
    )

    # ------------------------------------------
    # Test 8: Invalid Member ID
    # 测试8：无效会员编号
    # ------------------------------------------

    check_invalid_input(
        repository.filter_records,
        "Invalid member filter test",
        member_id=-1
    )

    # ------------------------------------------
    # Test 9: Invalid Date Range
    # 测试9：无效日期范围
    # ------------------------------------------

    check_invalid_input(
        repository.filter_records,
        "Invalid date range test",
        start_date="2015-07-31",
        end_date="2015-07-01"
    )

    # ------------------------------------------
    # Test 10: Invalid Item Name
    # 测试10：无效商品名称
    # ------------------------------------------

    check_invalid_input(
        repository.filter_records,
        "Invalid item filter test",
        item_name="   "
    )

    print("All multiple criteria filter tests passed.")


# ==================================================
# Main Test Program
# 主测试程序
# ==================================================

def main():

    print("==========================================")
    print("Basket Repository Testing")
    print("==========================================")

    # Create an independent test database
    # 创建独立测试数据库
    db_manager = DatabaseManager(":memory:")

    try:

        # ==========================================
        # Prepare Test Data
        # 准备测试数据
        # ==========================================

        loader = DataLoader(
            "Supermarket_dataset_PAI.csv"
        )

        raw_data = loader.load_data()

        cleaner = DataCleaner(raw_data)

        cleaned_data, basket_summary = (
            cleaner.clean_data()
        )

        # ==========================================
        # Prepare Test Database
        # 准备测试数据库
        # ==========================================

        db_manager.connect()

        db_manager.create_tables()

        db_manager.create_indexes()

        imported = db_manager.insert_data(
            cleaned_data
        )

        check_result(
            imported,
            "Test database initialisation"
        )

        db_manager.verify_database(
            cleaned_data
        )

        repository = BasketRepository(
            db_manager.connection
        )

        # ==========================================
        # Execute Repository Tests
        # 执行数据访问类测试
        # ==========================================

        all_records = test_get_all_records(
            repository,
            cleaned_data
        )

        test_member_search(
            repository,
            all_records
        )

        test_item_search(
            repository,
            all_records
        )

        test_date_search(
            repository,
            all_records,
            cleaned_data
        )

        test_date_range_search(
            repository,
            all_records,
            cleaned_data
        )

        test_multiple_filters(
            repository,
            all_records
        )

        # ==========================================
        # Final Test Result
        # 最终测试结果
        # ==========================================

        print("\n==========================================")
        print("All repository tests passed.")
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

        # Close and remove the in-memory database
        # 关闭并释放内存数据库
        db_manager.close()

    return 0


# Execute the test program
# 执行测试程序
if __name__ == "__main__":
    raise SystemExit(main())
