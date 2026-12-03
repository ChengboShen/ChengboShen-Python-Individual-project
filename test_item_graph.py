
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
# Graph and Algorithm Tests
# 图结构及算法测试
# ==================================================

def test_item_graph():

    graph = ItemGraph()

    # ==================================================
    # Test 1: Empty Graph
    # 测试1：空图
    # ==================================================

    print("\n--- Test 1: Empty Graph ---")

    check_result(
        graph.get_nodes() == []

        and graph.get_graph_summary() == {
            "node_count": 0,
            "edge_count": 0
        }

        and graph.get_frequent_pairs() == []

        and graph.get_related_items("whole milk") == []

        and graph.breadth_first_search("whole milk") == [],

        "Empty graph test"
    )

    # An empty basket should not change the graph
    # 空购物篮不应改变图结构
    graph.add_basket([])

    check_result(
        graph.get_nodes() == [],
        "Empty basket test"
    )

    # ==================================================
    # Prepare Test Baskets
    # 准备测试购物篮
    # ==================================================

    baskets = [
        ["whole milk", "whole milk", "bread", "apple"],
        ["whole milk", "bread"],
        ["whole milk", "yogurt"],
        ["bread", "yogurt"],
        ["apple", "bread"],
        ["soda"]
    ]

    for basket in baskets:

        graph.add_basket(basket)

    # ==================================================
    # Test 2: Graph Construction
    # 测试2：图结构构建
    # ==================================================

    print("\n--- Test 2: Graph Construction ---")

    expected_nodes = {
        "whole milk",
        "bread",
        "apple",
        "yogurt",
        "soda"
    }

    summary = graph.get_graph_summary()

    print("Graph nodes:", graph.get_nodes())

    print("Graph summary:", summary)

    check_result(
        set(graph.get_nodes()) == expected_nodes

        and summary == {
            "node_count": 5,
            "edge_count": 5
        },

        "Graph construction test"
    )

    # ==================================================
    # Test 3: Edge Weights and Duplicate Items
    # 测试3：边权重及重复商品
    # ==================================================

    print("\n--- Test 3: Edge Weights ---")

    milk_bread = graph.get_edge_weight(
        "whole milk",
        "bread"
    )

    bread_milk = graph.get_edge_weight(
        "bread",
        "whole milk"
    )

    print("Milk -> Bread:", milk_bread)

    print("Bread -> Milk:", bread_milk)

    check_result(
        milk_bread == 2

        and bread_milk == 2

        and graph.get_edge_weight(
            "whole milk",
            "apple"
        ) == 1

        and graph.get_edge_weight(
            "apple",
            "bread"
        ) == 2

        and graph.get_edge_weight(
            "whole milk",
            "whole milk"
        ) == 0

        and graph.get_edge_weight(
            "apple",
            "yogurt"
        ) == 0

        and graph.get_edge_weight(
            "whole milk",
            "unknown item"
        ) == 0,

        "Edge weight and duplicate item test"
    )

    # ==================================================
    # Test 4: Frequent Item Pairs
    # 测试4：高频商品组合
    # ==================================================

    print("\n--- Test 4: Frequent Item Pairs ---")

    expected_pairs = [
        ("apple", "bread", 2),
        ("bread", "whole milk", 2),
        ("apple", "whole milk", 1),
        ("bread", "yogurt", 1),
        ("whole milk", "yogurt", 1)
    ]

    actual_pairs = graph.get_frequent_pairs()

    for item_a, item_b, weight in actual_pairs:

        print(
            item_a,
            "+",
            item_b,
            ":",
            weight
        )

    check_result(
        actual_pairs == expected_pairs

        and graph.get_frequent_pairs(2)
        == expected_pairs[:2]

        and graph.get_frequent_pairs(100)
        == expected_pairs,

        "Frequent item pairs test"
    )

    # ==================================================
    # Test 5: Related Item Recommendations
    # 测试5：商品关联推荐
    # ==================================================

    print("\n--- Test 5: Related Item Recommendations ---")

    expected_recommendations = [
        ("apple", 2),
        ("whole milk", 2),
        ("yogurt", 1)
    ]

    recommendations = graph.get_related_items(
        "bread"
    )

    print("Related items for bread:")

    for item_name, weight in recommendations:

        print(item_name, ":", weight)

    check_result(
        recommendations == expected_recommendations

        and graph.get_related_items("bread", 1)
        == expected_recommendations[:1]

        and graph.get_related_items("bread", 100)
        == expected_recommendations

        and graph.get_related_items("  BREAD  ")
        == expected_recommendations

        and graph.get_related_items("unknown item")
        == []

        and graph.get_related_items("soda")
        == [],

        "Related item recommendations test"
    )

    # ==================================================
    # Test 6: Breadth-First Search
    # 测试6：广度优先搜索
    # ==================================================

    print("\n--- Test 6: Breadth-First Search ---")

    expected_bfs = [
        ("apple", 0),
        ("whole milk", 1),
        ("bread", 1),
        ("yogurt", 2)
    ]

    actual_bfs = graph.breadth_first_search(
        "apple"
    )

    print("BFS starting from apple:")

    for item_name, depth in actual_bfs:

        print(
            item_name,
            "| Depth:",
            depth
        )

    check_result(
        actual_bfs == expected_bfs

        and graph.breadth_first_search(
            "apple", 0
        ) == expected_bfs[:1]

        and graph.breadth_first_search(
            "apple", 1
        ) == expected_bfs[:3]

        and graph.breadth_first_search(
            "apple", 2
        ) == expected_bfs

        and graph.breadth_first_search(
            "soda"
        ) == [("soda", 0)]

        and graph.breadth_first_search(
            "unknown item"
        ) == []

        and graph.breadth_first_search(
            "  APPLE  "
        ) == expected_bfs,

        "Breadth-first search test"
    )

    # ==================================================
    # Test 7: Invalid Inputs
    # 测试7：无效输入
    # ==================================================

    print("\n--- Test 7: Invalid Inputs ---")

    before_summary = graph.get_graph_summary()

    before_pairs = graph.get_frequent_pairs(100)

    invalid_limits = [
        -1,
        0,
        "10",
        2.5,
        True,
        None
    ]

    for limit in invalid_limits:

        check_invalid_input(
            graph.get_frequent_pairs,
            limit
        )

        check_invalid_input(
            graph.get_related_items,
            "bread",
            limit
        )

    invalid_depths = [
        -1,
        "2",
        1.5,
        True
    ]

    for depth in invalid_depths:

        check_invalid_input(
            graph.breadth_first_search,
            "apple",
            depth
        )

    check_invalid_input(
        graph.add_basket,
        "whole milk"
    )

    check_invalid_input(
        graph.add_basket,
        ["banana", ""]
    )

    check_invalid_input(
        graph.add_basket,
        ["banana", 123]
    )

    check_invalid_input(
        graph.get_related_items,
        ""
    )

    check_invalid_input(
        graph.breadth_first_search,
        None
    )

    check_result(
        graph.get_graph_summary() == before_summary

        and graph.get_frequent_pairs(100)
        == before_pairs

        and "banana" not in graph.get_nodes(),

        "Invalid input and graph preservation test"
    )

    # ==================================================
    # Test 8: Graph Updates
    # 测试8：图结构更新
    # ==================================================

    print("\n--- Test 8: Graph Updates ---")

    # Add a new relationship
    # 添加新的商品关联
    graph.add_basket([
        "  YOGURT  ",
        "apple",
        "yogurt"
    ])

    check_result(
        graph.get_edge_weight(
            "apple",
            "yogurt"
        ) == 1

        and graph.get_graph_summary() == {
            "node_count": 5,
            "edge_count": 6
        },

        "New edge test"
    )

    # Increase an existing edge weight
    # 增加已有边的权重
    graph.add_basket([
        "whole milk",
        "bread"
    ])

    check_result(
        graph.get_edge_weight(
            "whole milk",
            "bread"
        ) == 3

        and graph.get_frequent_pairs(1)
        == [("bread", "whole milk", 3)]

        and graph.get_graph_summary() == {
            "node_count": 5,
            "edge_count": 6
        },

        "Existing edge update test"
    )

    check_result(
        graph.breadth_first_search("apple", 1)
        == [
            ("apple", 0),
            ("whole milk", 1),
            ("bread", 1),
            ("yogurt", 1)
        ],

        "BFS after graph update test"
    )

    print("\nFinal graph summary:")

    print(graph.get_graph_summary())

    print("\nAll graph tests passed.")


# ==================================================
# Main Test Program
# 主测试程序
# ==================================================

def main():

    print("==========================================")
    print("Item Co-occurrence Graph Testing")
    print("==========================================")

    try:

        test_item_graph()

        print("\n==========================================")
        print("All graph tests completed successfully.")
        print("==========================================")

    except (
        ValueError,
        RuntimeError
    ) as error:

        print(f"\nTest error: {error}")

        return 1

    return 0


# Execute the test program
# 执行测试程序
if __name__ == "__main__":
    raise SystemExit(main())
