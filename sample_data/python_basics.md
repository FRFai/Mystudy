# Python 编程基础教程

## 一、变量与数据类型

### 1.1 变量
Python 是动态类型语言，变量不需要声明类型。变量名区分大小写。

```python
name = "小明"       # 字符串
age = 20            # 整数
height = 1.75       # 浮点数
is_student = True   # 布尔值
```

### 1.2 基本数据类型
- **int**: 整数，如 1, 100, -5
- **float**: 浮点数，如 3.14, -0.5, 2.0
- **str**: 字符串，用单引号或双引号括起来
- **bool**: 布尔值，True 或 False
- **NoneType**: 空值，None

### 1.3 字符串操作
```python
s = "Hello, Python!"
s.upper()           # "HELLO, PYTHON!"
s.lower()           # "hello, python!"
s.replace("Python", "World")  # "Hello, World!"
s.split(",")        # ["Hello", " Python!"]
len(s)              # 14
"Python" in s       # True（检查子串）
```

## 二、控制流

### 2.1 条件语句
```python
age = 18
if age >= 18:
    print("成年")
elif age >= 6:
    print("未成年")
else:
    print("儿童")
```

### 2.2 循环
**for 循环**：遍历可迭代对象
```python
# 遍历列表
for fruit in ["苹果", "香蕉", "橙子"]:
    print(fruit)

# 使用 range
for i in range(5):      # 0, 1, 2, 3, 4
    print(i)

# 遍历字典
scores = {"语文": 90, "数学": 95}
for subject, score in scores.items():
    print(f"{subject}: {score}")
```

**while 循环**：条件满足时重复执行
```python
count = 0
while count < 3:
    print(f"第 {count + 1} 次循环")
    count += 1
```

## 三、数据结构

### 3.1 列表（List）
有序、可变、允许重复元素。
```python
fruits = ["苹果", "香蕉", "橙子"]
fruits.append("葡萄")       # 添加元素
fruits.remove("香蕉")       # 删除元素
fruits[0]                   # 访问第一个元素 "苹果"
fruits[-1]                  # 访问最后一个元素
len(fruits)                 # 列表长度
fruits.sort()               # 排序
```

### 3.2 字典（Dict）
键值对存储，键唯一，可变。
```python
student = {
    "name": "小明",
    "age": 20,
    "scores": {"语文": 90, "数学": 95}
}
student["name"]             # 访问 "小明"
student.get("grade", "未知") # 安全访问，不存在返回默认值
student["grade"] = "A"      # 添加新键值对
student.keys()              # 获取所有键
student.values()            # 获取所有值
```

### 3.3 元组（Tuple）
有序、不可变。
```python
point = (10, 20)
x, y = point               # 解包
```

### 3.4 集合（Set）
无序、不重复。
```python
tags = {"python", "编程", "教程"}
tags.add("基础")
tags.remove("编程")
```

## 四、函数

### 4.1 定义和调用
```python
def greet(name, greeting="你好"):
    """向指定的人打招呼"""
    return f"{greeting}，{name}！"

print(greet("小明"))          # "你好，小明！"
print(greet("小红", "Hello")) # "Hello，小红！"
```

### 4.2 不定长参数
```python
def sum_all(*args):
    """接收任意数量的参数"""
    return sum(args)

def print_info(**kwargs):
    """接收任意数量的关键字参数"""
    for key, value in kwargs.items():
        print(f"{key}: {value}")

print(sum_all(1, 2, 3, 4, 5))  # 15
print_info(name="小明", age=20)
```

### 4.3 Lambda 表达式
```python
square = lambda x: x ** 2
print(square(5))  # 25

numbers = [1, 2, 3, 4, 5]
even = list(filter(lambda x: x % 2 == 0, numbers))
print(even)  # [2, 4]
```

## 五、面向对象编程

### 5.1 类与对象
```python
class Student:
    # 类属性（所有实例共享）
    school = "第一中学"

    # 构造方法
    def __init__(self, name, age):
        self.name = name      # 实例属性
        self.age = age
        self.scores = []

    # 实例方法
    def add_score(self, score):
        self.scores.append(score)

    def average(self):
        if not self.scores:
            return 0
        return sum(self.scores) / len(self.scores)

    def __str__(self):
        return f"学生: {self.name}, 年龄: {self.age}"

# 创建对象
stu = Student("小明", 18)
stu.add_score(90)
stu.add_score(85)
print(stu.average())  # 87.5
```

### 5.2 继承
```python
class CollegeStudent(Student):
    def __init__(self, name, age, major):
        super().__init__(name, age)
        self.major = major

    def __str__(self):
        return f"大学生: {self.name}, 专业: {self.major}"
```

## 六、文件操作

### 6.1 读取文件
```python
# 方式一：自动关闭
with open("data.txt", "r", encoding="utf-8") as f:
    content = f.read()          # 读取全部
    # lines = f.readlines()     # 读取所有行
    # for line in f:           # 逐行读取
    #     print(line.strip())
```

### 6.2 写入文件
```python
with open("output.txt", "w", encoding="utf-8") as f:
    f.write("Hello, World!\n")
    f.writelines(["line1\n", "line2\n"])
```

## 七、异常处理

```python
try:
    result = 10 / 0
except ZeroDivisionError as e:
    print(f"除数不能为零: {e}")
except ValueError as e:
    print(f"值错误: {e}")
except Exception as e:
    print(f"未知错误: {e}")
else:
    print("没有发生异常")
finally:
    print("无论是否异常都会执行")
```

## 八、模块与包

### 8.1 导入模块
```python
import math
from datetime import datetime
import requests as req

print(math.pi)          # 3.14159...
print(datetime.now())   # 当前时间
```

### 8.2 自定义模块
创建 `mymodule.py`：
```python
def hello():
    print("Hello from mymodule!")
```

在其他文件中使用：
```python
import mymodule
mymodule.hello()
```

## 九、列表推导式

简洁的创建列表的方式：
```python
# 基本形式
squares = [x ** 2 for x in range(10)]
print(squares)  # [0, 1, 4, 9, 16, 25, 36, 49, 64, 81]

# 带条件
even_squares = [x ** 2 for x in range(10) if x % 2 == 0]

# 嵌套循环
pairs = [(x, y) for x in [1, 2] for y in [3, 4]]
# [(1, 3), (1, 4), (2, 3), (2, 4)]
```

## 十、装饰器

装饰器是在不修改函数代码的情况下扩展功能的方式。

```python
def timer(func):
    """计算函数执行时间的装饰器"""
    import time
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"{func.__name__} 执行耗时: {end - start:.4f}秒")
        return result
    return wrapper

@timer
def slow_function():
    import time
    time.sleep(0.5)
    return "完成"

# 等价于: slow_function = timer(slow_function)
slow_function()  # 输出: slow_function 执行耗时: 0.5001秒
```

## 十一、常用标准库

### 11.1 os 模块 - 操作系统接口
```python
import os
os.getcwd()         # 获取当前目录
os.listdir(".")     # 列出目录内容
os.path.exists("file.txt")  # 检查路径是否存在
os.path.join("dir", "file.txt")  # 拼接路径
```

### 11.2 json 模块 - JSON 处理
```python
import json

# Python 字典转 JSON 字符串
data = {"name": "小明", "age": 20}
json_str = json.dumps(data, ensure_ascii=False)
print(json_str)  # {"name": "小明", "age": 20}

# JSON 字符串转 Python 字典
parsed = json.loads(json_str)
print(parsed["name"])  # 小明
```

### 11.3 datetime 模块 - 日期时间
```python
from datetime import datetime, timedelta

now = datetime.now()
print(now.strftime("%Y-%m-%d %H:%M:%S"))  # 2026-05-02 14:30:00

tomorrow = now + timedelta(days=1)
print(tomorrow.date())
```
