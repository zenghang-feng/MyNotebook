# class Student(object):
#     pass
#
#
# bart = Student()
# bart.name = 'Bart Simpson'
# print(bart.name)

# import torchvision
# data = torchvision.datasets.OxfordIIITPet(root='data', target_types='segmentation', download=True)

# import pandas as pd


# 例如老家屋子里的洗脸盆太小了，整体环境很一般，自然的就不会想回去住
# 匮乏带来的影响还是很深远的，有些遗憾终将难以释怀，持续的心力消耗导致没有什么想法去做一些其他的事情

"""
2026-12-21:
 -- 怎样的减仓策略，16.4及以下分别有400股，16.4的100股，16.08的100股，15.9的100股，14.8的100股，理想情况下16.5可以卖出400股，但是16.5可能是日布林线的上轨了，不一定能够达到
 -- 还有16.9的200股，17的100股，18.4的100股
 -- 最后是27.3的300股
 -- 今天收盘是15.58，再关注一下后续的走势，

 -- 仓位管理，可以接受的资金波动应该也是慢慢变化的

 -- 黄金股ETF华夏到达下轨1.6可以建底仓

 -- 恒瑞医药到达下轨41左右也可以建底仓

 -- 最近依旧是各类题材轮动，通信ETF华夏的波动挺小了，大概是和指数的趋势差不多，指数是横盘的状态，守着3600的底
"""


import tkinter as tk

class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("简易计算器")
        self.root.resizable(False, False)
        self.root.geometry("300x400")

        self.expression = ""
        self.input_var = tk.StringVar()

        self.create_widgets()

    def create_widgets(self):
        # 显示框
        entry = tk.Entry(self.root, textvariable=self.input_var, font=("Arial", 20),
                         bd=10, insertwidth=4, width=14, justify='right')
        entry.grid(row=0, column=0, columnspan=4, pady=10)

        # 按钮文本和位置
        buttons = [
            ['7', '8', '9', '/'],
            ['4', '5', '6', '*'],
            ['1', '2', '3', '-'],
            ['C', '0', '=', '+']
        ]

        for i, row in enumerate(buttons):
            for j, text in enumerate(row):
                if text == '=':
                    btn = tk.Button(self.root, text=text, padx=20, pady=20, font=("Arial", 14),
                                    bg="lightblue", command=self.calculate)
                elif text == 'C':
                    btn = tk.Button(self.root, text=text, padx=20, pady=20, font=("Arial", 14),
                                    bg="orange", command=self.clear)
                else:
                    btn = tk.Button(self.root, text=text, padx=20, pady=20, font=("Arial", 14),
                                    command=lambda t=text: self.append(t))
                btn.grid(row=i+1, column=j, sticky="nsew")

        # 让按钮随窗口缩放
        for i in range(4):
            self.root.grid_columnconfigure(i, weight=1)
        for i in range(1, 5):
            self.root.grid_rowconfigure(i, weight=1)

    def append(self, char):
        self.expression += str(char)
        self.input_var.set(self.expression)

    def clear(self):
        self.expression = ""
        self.input_var.set("")

    def calculate(self):
        try:
            result = eval(self.expression)
            self.input_var.set(result)
            self.expression = str(result)
        except:
            self.input_var.set("错误")
            self.expression = ""

if __name__ == "__main__":
    root = tk.Tk()
    app = Calculator(root)
    root.mainloop()