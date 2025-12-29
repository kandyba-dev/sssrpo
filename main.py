
main_list = [1 ,123 ,54, 324, 2323, 4, 234, 2341, 3, 12, 43, 54, 35, 3456]


def main_func():
    perest = False
    for iter_number in range(len(main_list) - 1):
        if perest:
            return None
        for next_iter_number in range(iter_number + 1, len(main_list) - 1):
            if main_list[iter_number] >= main_list[next_iter_number]:
                asd = main_list[iter_number]
                main_list[iter_number] = main_list[next_iter_number]
                main_list[next_iter_number] = asd
                perest = True


main_func()
for iter_number in range(len(main_list) - 1):
    print(main_list[iter_number])
