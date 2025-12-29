def bubble_sort_optimized(arr):
    for i in range(len(arr) - 1):
        swapped = False
        for j in range(len(arr) - 1 - i):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            print(f"Цикл завершил свое выполнение на {i} итерации")
            return

numbers = [11, 11, 12, 11, 11, 11, 90]
numbers = [64, 34, 25, 12, 22, 11, 90]
print("До сортировки:", numbers)
bubble_sort_optimized(numbers)
print("После сортировки:", numbers)


def find_max_of_row_max_compact(matrix):
    """
    Найти максимальный элемент среди элементов строк двухмерного массива целых чисел.
    Определить номер строки и столбца для такого элемента
    """
    if not matrix or not matrix[0]:
        return None, None, None

    max_value = float('-inf')
    max_row = -1
    max_col = -1

    for i, row in enumerate(matrix):
        if not row:
            continue

        row_max_value = max(row)
        row_max_index = row.index(row_max_value)

        if row_max_value > max_value:
            max_value = row_max_value
            max_row = i
            max_col = row_max_index

    return max_value, max_row + 1, max_col + 1

matrix = [
    [10, 20, 30],
    [40, 50, 60],
    [70, 80, 90],
    [25, 35, 45]
]
print(find_max_of_row_max_compact(matrix))