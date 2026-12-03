
import sqlite3

from itertools import combinations

from data_loader import DataLoader
from data_cleaner import DataCleaner
from database_manager import DatabaseManager
from basket_repository import BasketRepository
from basket_analytics import BasketAnalytics
from item_graph import ItemGraph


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


def check_invalid_input(method, *args):

    try:

        method(*args)

    except ValueError as error:

        print("Validation message:", error)

    else:

        raise RuntimeError(
            "Invalid input test failed."
        )


# ==================================================
# Part 1: Small Dataset Integration Tests
# 第一部分：小型数据集集成测试
# ==================================================

def test_small_graph_integration():

    print("\n========== Small Graph Integration Tests ==========")

    db_manager = DatabaseManager(":memory:")

    try:

        db_manager.connect()
        db_manager.create_tables()
        db_manager.create_indexes()

        repository = BasketRepository(
            db_manager.connection
        )

        analytics = BasketAnalytics(
            db_manager.connection
        )

        # ==============================================
        # Test 1: Empty Database
        # 测试1：空数据库
        # ==============================================

        print("\n--- Test 1: Empty Database ---")

        graph = analytics.build_item_graph()

        check_result(
            isinstance(graph, ItemGraph)

            and analytics.get_item_graph_summary() == {
                "node_count": 0,
                "edge_count": 0
            }

            and analytics.get_frequent_item_pairs() == []

            and analytics.get_related_items(
                "whole milk"
            ) == []

            and analytics.search_related_items(
                "whole milk"
            ) == [],

            "Empty graph integration test"
        )

        # ==============================================
        # Prepare Test Data
        # 准备测试数据
        # ==============================================

        test_data = [
            (1001, "2015-01-01", "whole milk"),
            (1001, "2015-01-01", "whole milk"),
            (1001, "2015-01-01", "bread"),
            (1001, "2015-01-01", "apple"),

            (1002, "2015-01-02", "whole milk"),
            (1002, "2015-01-02", "bread"),

            (1003, "2015-01-03", "whole milk"),
            (1003, "2015-01-03", "yogurt"),

            (1004, "2015-01-04", "bread"),
            (1004, "2015-01-04", "yogurt"),

            (1005, "2015-01-05", "apple"),
            (1005, "2015-01-05", "bread"),

            (1006, "2015-01-06", "soda")
        ]

        for member_id, date, item_name in test_data:

            repository.add_record(
                member_id,
                date,
                item_name
            )

        # ==============================================
        # Test 2: Graph Construction
        # 测试2：数据库图结构构建
        # ==============================================

        print("\n--- Test 2: Graph Construction ---")

        graph = analytics.build_item_graph()

        expected_nodes = {
            "whole milk",
            "bread",
            "apple",
            "yogurt",
            "soda"
        }

        expected_summary = {
            "node_count": 5,
            "edge_count": 5
        }

        print("Graph summary:", graph.get_graph_summary())

        check_result(
            set(graph.get_nodes()) == expected_nodes

            and graph.get_graph_summary()
            == expected_summary

            and analytics.get_item_graph_summary()
            == expected_summary

            and analytics.get_dataset_summary()[
                "total_baskets"
            ] == 6

            and analytics.get_dataset_summary()[
                "total_records"
            ] == 13,

            "Database graph construction test"
        )

        # ==============================================
        # Test 3: Frequent Item Pairs
        # 测试3：高频商品组合
        # ==============================================

        print("\n--- Test 3: Frequent Item Pairs ---")

        expected_pairs = [
            ("apple", "bread", 2),
            ("bread", "whole milk", 2),
            ("apple", "whole milk", 1),
            ("bread", "yogurt", 1),
            ("whole milk", "yogurt", 1)
        ]

        actual_pairs = (
            analytics.get_frequent_item_pairs()
        )

        for record in actual_pairs:

            print(record)

        check_result(
            actual_pairs == expected_pairs

            and analytics.get_frequent_item_pairs(2)
            == expected_pairs[:2]

            and analytics.get_frequent_item_pairs(100)
            == expected_pairs

            and graph.get_edge_weight(
                "whole milk",
                "bread"
            ) == 2

            and graph.get_edge_weight(
                "whole milk",
                "whole milk"
            ) == 0,

            "Database frequent item pairs test"
        )

        # ==============================================
        # Test 4: Related Item Recommendations
        # 测试4：商品关联推荐
        # ==============================================

        print("\n--- Test 4: Related Items ---")

        expected_related = [
            ("apple", 2),
            ("whole milk", 2),
            ("yogurt", 1)
        ]

        actual_related = (
            analytics.get_related_items("bread")
        )

        print("Related items for bread:", actual_related)

        check_result(
            actual_related == expected_related

            and analytics.get_related_items(
                "bread", 1
            ) == expected_related[:1]

            and analytics.get_related_items(
                "  BREAD  "
            ) == expected_related

            and analytics.get_related_items(
                "soda"
            ) == []

            and analytics.get_related_items(
                "unknown item"
            ) == [],

            "Database related item recommendations test"
        )

        # ==============================================
        # Test 5: Breadth-First Search
        # 测试5：广度优先搜索
        # ==============================================

        print("\n--- Test 5: BFS Integration ---")

        expected_bfs = [
            ("apple", 0),
            ("whole milk", 1),
            ("bread", 1),
            ("yogurt", 2)
        ]

        actual_bfs = analytics.search_related_items(
            "apple"
        )

        for record in actual_bfs:

            print(record)

        check_result(
            actual_bfs == expected_bfs

            and analytics.search_related_items(
                "apple", 0
            ) == expected_bfs[:1]

            and analytics.search_related_items(
                "apple", 1
            ) == expected_bfs[:3]

            and analytics.search_related_items(
                "apple", 2
            ) == expected_bfs

            and analytics.search_related_items(
                "soda"
            ) == [("soda", 0)]

            and analytics.search_related_items(
                "unknown item"
            ) == [],

            "Database BFS integration test"
        )

        # ==============================================
        # Test 6: Invalid Inputs
        # 测试6：无效输入
        # ==============================================

        print("\n--- Test 6: Invalid Inputs ---")

        before_records = repository.get_all_records()

        check_invalid_input(
            analytics.get_frequent_item_pairs,
            0
        )

        check_invalid_input(
            analytics.get_related_items,
            "bread",
            -1
        )

        check_invalid_input(
            analytics.get_related_items,
            ""
        )

        check_invalid_input(
            analytics.search_related_items,
            "apple",
            -1
        )

        check_invalid_input(
            analytics.search_related_items,
            "apple",
            True
        )

        check_result(
            repository.get_all_records()
            == before_records

            and analytics.get_frequent_item_pairs()
            == expected_pairs,

            "Invalid graph integration input test"
        )

        # ==============================================
        # Test 7: Graph Analysis After CRUD
        # 测试7：CRUD后的图分析
        # ==============================================

        print("\n--- Test 7: Graph Analysis After CRUD ---")

        # Add apple to the basket containing soda
        # 将苹果加入原本只有汽水的购物篮
        new_id = repository.add_record(
            1006,
            "2015-01-06",
            "apple"
        )

        updated_graph = analytics.build_item_graph()

        check_result(
            updated_graph.get_edge_weight(
                "apple",
                "soda"
            ) == 1

            and analytics.get_item_graph_summary() == {
                "node_count": 5,
                "edge_count": 6
            }

            and analytics.get_related_items("soda")
            == [("apple", 1)]

            and analytics.search_related_items(
                "soda", 1
            ) == [
                ("soda", 0),
                ("apple", 1)
            ],

            "Graph analysis after insert test"
        )

        # Change apple to a new product
        # 将苹果修改为一种新商品
        repository.update_record(
            new_id,
            1006,
            "2015-01-06",
            "banana"
        )

        updated_graph = analytics.build_item_graph()

        check_result(
            updated_graph.get_edge_weight(
                "apple",
                "soda"
            ) == 0

            and updated_graph.get_edge_weight(
                "banana",
                "soda"
            ) == 1

            and analytics.get_item_graph_summary() == {
                "node_count": 6,
                "edge_count": 6
            }

            and analytics.get_related_items("soda")
            == [("banana", 1)]

            and analytics.search_related_items("soda")
            == [
                ("soda", 0),
                ("banana", 1)
            ],

            "Graph analysis after update test"
        )

        # Delete the added purchase record
        # 删除新增购买记录
        repository.delete_record(new_id)

        check_result(
            analytics.get_item_graph_summary()
            == expected_summary

            and analytics.get_frequent_item_pairs()
            == expected_pairs

            and analytics.get_related_items("soda")
            == []

            and analytics.search_related_items("soda")
            == [("soda", 0)]

            and "banana" not in
            analytics.build_item_graph().get_nodes()

            and repository.get_all_records()
            == before_records,

            "Graph analysis after delete test"
        )

        print("\nFinal graph summary:")

        print(analytics.get_item_graph_summary())

        print("\nAll small graph integration tests passed.")

    finally:

        db_manager.close()


# ==================================================
# Part 2: Full Dataset Integration Tests
# 第二部分：完整数据集集成测试
# ==================================================

def test_full_graph_integration():

    print("\n========== Full Graph Integration Tests ==========")

    db_manager = DatabaseManager(":memory:")

    try:

        # Load and clean the original dataset
        # 加载并清洗原始数据集
        loader = DataLoader(
            "Supermarket_dataset_PAI.csv"
        )

        raw_data = loader.load_data()

        cleaner = DataCleaner(raw_data)

        cleaned_data, basket_summary = (
            cleaner.clean_data()
        )

        # Initialise the test database
        # 初始化测试数据库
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

        repository = BasketRepository(
            db_manager.connection
        )

        analytics = BasketAnalytics(
            db_manager.connection
        )

        before_records = repository.get_all_records()

        # Build the graph from the SQL database
        # 从SQL数据库构建商品共现图
        graph = analytics.build_item_graph()

        # ==============================================
        # Calculate Independent Expected Pair Weights
        # 独立计算预期商品组合权重
        # ==============================================

        expected_pair_counts = {}

        expected_nodes = set(
            cleaned_data["itemDescription"]
        )

        # Group the cleaned data independently
        # 对清洗后的数据进行独立分组
        grouped_baskets = cleaned_data.groupby(
            "Basket_ID"
        )["itemDescription"]

        total_pair_occurrences = 0

        for basket_id, items in grouped_baskets:

            # Remove duplicate items within the basket
            # 去除购物篮内部重复商品
            unique_items = sorted(set(items))

            # Generate independent item combinations
            # 独立生成商品组合
            for item_a, item_b in combinations(
                unique_items,
                2
            ):

                pair = (item_a, item_b)

                if pair in expected_pair_counts:

                    expected_pair_counts[pair] += 1

                else:

                    expected_pair_counts[pair] = 1

                total_pair_occurrences += 1

        # Convert pair counts into a ranking
        # 将商品组合计数转换为排名
        expected_pairs = []

        for pair, weight in expected_pair_counts.items():

            expected_pairs.append((
                pair[0],
                pair[1],
                weight
            ))

        expected_pairs = sorted(
            expected_pairs,
            key=lambda record: (
                -record[2],
                record[0],
                record[1]
            )
        )

        # ==============================================
        # Test 1: Full Graph Construction
        # 测试1：完整图结构构建
        # ==============================================

        print("\n--- Test 1: Full Graph Construction ---")

        summary = graph.get_graph_summary()

        expected_summary = {
            "node_count": len(expected_nodes),
            "edge_count": len(expected_pair_counts)
        }

        print("Graph nodes:", summary["node_count"])

        print("Graph edges:", summary["edge_count"])

        print(
            "Total pair occurrences:",
            total_pair_occurrences
        )

        check_result(
            set(graph.get_nodes()) == expected_nodes

            and summary == expected_summary

            and analytics.get_item_graph_summary()
            == expected_summary,

            "Full graph construction test"
        )

        # ==============================================
        # Test 2: Complete Frequent Item Pairs
        # 测试2：完整高频商品组合
        # ==============================================

        print("\n--- Test 2: Full Frequent Item Pairs ---")

        actual_pairs = graph.get_frequent_pairs(
            max(1, len(expected_pairs))
        )

        top_pairs = analytics.get_frequent_item_pairs(10)

        print("Top 10 frequent item pairs:")

        for item_a, item_b, weight in top_pairs:

            print(
                item_a,
                "+",
                item_b,
                ":",
                weight
            )

        total_actual_weight = 0

        for item_a, item_b, weight in actual_pairs:

            total_actual_weight += weight

            # Verify both directions of every edge
            # 验证每条边的两个方向
            if (
                graph.get_edge_weight(item_a, item_b)
                != weight

                or graph.get_edge_weight(item_b, item_a)
                != weight

                or item_a == item_b
            ):

                raise RuntimeError(
                    "Graph edge verification failed."
                )

        print("Total actual edge weight:", total_actual_weight)

        check_result(
            actual_pairs == expected_pairs

            and top_pairs == expected_pairs[:10]

            and total_actual_weight
            == total_pair_occurrences,

            "Full frequent item pairs test"
        )

        # ==============================================
        # Test 3: Full Item Recommendations
        # 测试3：完整商品关联推荐
        # ==============================================

        print("\n--- Test 3: Full Item Recommendations ---")

        expected_neighbours = {}

        for item_name in expected_nodes:

            expected_neighbours[item_name] = {}

        # Build independent expected relationships
        # 构建独立的预期商品关联
        for item_a, item_b, weight in expected_pairs:

            expected_neighbours[item_a][item_b] = weight

            expected_neighbours[item_b][item_a] = weight

        # Verify recommendations for every product
        # 验证每种商品的关联推荐
        verified_items = 0

        for item_name in expected_nodes:

            expected_related = list(
                expected_neighbours[item_name].items()
            )

            expected_related = sorted(
                expected_related,
                key=lambda record: (
                    -record[1],
                    record[0]
                )
            )

            actual_related = graph.get_related_items(
                item_name,
                max(1, len(expected_related))
            )

            if actual_related != expected_related:

                raise RuntimeError(
                    "Recommendation verification failed: "
                    + item_name
                )

            verified_items += 1

        # Verify the integrated recommendation method
        # 验证集成后的商品推荐方法
        target_item = "whole milk"

        expected_milk_related = sorted(
            expected_neighbours[target_item].items(),
            key=lambda record: (
                -record[1],
                record[0]
            )
        )

        actual_milk_related = analytics.get_related_items(
            target_item,
            10
        )

        print("Top 10 related items for whole milk:")

        for item_name, weight in actual_milk_related:

            print(item_name, ":", weight)

        print(
            "Verified product recommendations:",
            verified_items
        )

        check_result(
            actual_milk_related
            == expected_milk_related[:10]

            and verified_items == len(expected_nodes),

            "Full item recommendations test"
        )

        # ==============================================
        # Test 4: Full Breadth-First Search
        # 测试4：完整图广度优先搜索
        # ==============================================

        print("\n--- Test 4: Full BFS ---")

        start_item = "whole milk"

        # Calculate expected depths using level expansion
        # 使用逐层扩展独立计算预期搜索深度
        expected_depths = {
            start_item: 0
        }

        frontier = {start_item}

        depth = 0

        while frontier:

            next_frontier = set()

            for item_name in frontier:

                for neighbour in expected_neighbours[item_name]:

                    if neighbour not in expected_depths:

                        next_frontier.add(neighbour)

            depth += 1

            for item_name in next_frontier:

                expected_depths[item_name] = depth

            frontier = next_frontier

        actual_bfs = analytics.search_related_items(
            start_item
        )

        actual_depths = dict(actual_bfs)

        print("Starting item:", start_item)

        print("Reachable items:", len(actual_bfs))

        print(
            "Maximum depth:",
            max(actual_depths.values())
        )

        # Count the number of items at each depth
        # 统计每个搜索深度的商品数量
        depth_distribution = {}

        for item_name, item_depth in actual_bfs:

            if item_depth in depth_distribution:

                depth_distribution[item_depth] += 1

            else:

                depth_distribution[item_depth] = 1

        for item_depth in sorted(depth_distribution):

            print(
                "Depth:",
                item_depth,
                "| Items:",
                depth_distribution[item_depth]
            )

        expected_depth_one = {}

        for item_name, item_depth in expected_depths.items():

            if item_depth <= 1:

                expected_depth_one[item_name] = item_depth

        actual_depth_one = analytics.search_related_items(
            start_item,
            1
        )

        check_result(
            actual_depths == expected_depths

            and len(actual_bfs) == len(actual_depths)

            and actual_bfs[0] == (start_item, 0)

            and dict(actual_depth_one)
            == expected_depth_one

            and len(actual_depth_one)
            == len(expected_depth_one)

            and [record[1] for record in actual_bfs]
            == sorted(
                record[1] for record in actual_bfs
            )

            and repository.get_all_records()
            == before_records,

            "Full BFS and database preservation test"
        )

        print("\nAll full graph integration tests passed.")

    finally:

        db_manager.close()


# ==================================================
# Main Test Program
# 主测试程序
# ==================================================

def main():

    print("==========================================")
    print("Item Graph Database Integration Testing")
    print("==========================================")

    try:

        test_small_graph_integration()

        test_full_graph_integration()

        print("\n==========================================")
        print("All graph integration tests completed successfully.")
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

    return 0


# Execute the test program
# 执行测试程序
if __name__ == "__main__":
    raise SystemExit(main())
