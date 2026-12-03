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
# 止盈的时机是什么?有些难以确定，还是不太好判断后续的走势，再耐心观察一下吧，李大霄对大盘的预测还是比较准确的
# 云天化：26.6
# 黄金股ETF华夏：1.76
# 恒瑞医药：49.9
# 中国海防：？
# 华润三九：？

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