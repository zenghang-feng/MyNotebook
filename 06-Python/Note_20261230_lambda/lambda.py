def create_multipliers():
    return [lambda x: i * x for i in range(5)]

print([m(2) for m in create_multipliers()])

# 输出：[8, 8, 8, 8, 8]
# 原因是 lambda 中的 i 是自由变量，采用延迟绑定：调用时才去查找 i 的值。循环结束后 i 是 4，所以每个函数都得到 4 * 2。
# 修复方式：用默认参数在定义时绑定当前值。

funcs = [lambda x, i=i: i * x for i in range(5)]
print([f(2) for f in funcs])