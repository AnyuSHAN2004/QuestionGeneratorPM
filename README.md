# 数学练习题生成器

## 项目简介
本项目是一个**数学练习题生成工具**（加、减、乘、除）。  
它可以生成 **练习题 PDF**（学生使用）和 **答案 PDF**（老师使用）。  

## 功能特点
- 内置预设题型（九九乘法表、两位数加减法、三位数加减法等）  
- 支持自定义运算符、数字范围和结果范围  
- 自动避免重复题目  
- 支持标记随机题目为 ★（需竖式验算）  
- 一次生成两个 PDF：  
  - `<标题>.pdf` → 学生练习题  
  - `<标题>-答案.pdf` → 答案卷  

## 使用方法（可执行文件）
1. 找到已编译好的程序：  
```

dist/questionGeneration.exe

```
2. 直接运行（双击或命令行执行）：  
```

./questionGeneration.exe

````
3. 按提示操作：  
- 选择预设或自定义题型  
- 输入题目数量  
- 输入试卷标题  
- 指定多少题需要“★验算”  
4. 程序会在同一文件夹生成：  
- `questions.txt` （保存的题目）  
- `<标题>.pdf` （练习题 PDF）  
- `<标题>-答案.pdf` （答案 PDF）  

## 开发者说明
如需修改或重新打包：  
- 需要 Python **3.9+**  
- 安装依赖：  
```bash
pip install fpdf2
````

* 使用 PyInstaller 打包为 `.exe`：

  ```bash
  pyinstaller --onefile questionGeneration.py
  ```

## 输出示例

* `questions.txt`

  ```
  12,+,34
  56,-,23
  7,*,8
  ```
* `练习题.pdf` → 空白答案区，学生作答
* `练习题-答案.pdf` → 已填写答案，供老师参考

---

# Math Worksheet Generator

## Overview

This project is a **tool for generating math practice worksheets** (addition, subtraction, multiplication, division).
It exports both a **worksheet PDF** (for students) and an **answer PDF** (for teachers).

## Features

* Preset problem types (Multiplication table, double-digit addition/subtraction, three-digit addition/subtraction, etc.)
* Customizable operators, input ranges, and output ranges
* Automatically avoids duplicate problems
* Supports ★ marks for “check calculation” problems
* Always generates two PDFs:

  * `<title>.pdf` → Worksheet without answers
  * `<title>-答案.pdf` → Answer sheet with solutions

## Usage (Executable)

1. Locate the compiled program:

   ```
   dist/questionGeneration.exe
   ```
2. Run it directly (double-click or via terminal):

   ```
   ./questionGeneration.exe
   ```
3. Follow prompts in the terminal to:

   * Select a preset or customize
   * Enter number of questions
   * Provide a title
   * Choose how many ★ problems require verification
4. Output files will be saved in the same folder:

   * `questions.txt`
   * `<title>.pdf` (worksheet)
   * `<title>-答案.pdf` (answer sheet)

## For Developers

If you want to modify or rebuild the project:

* Python **3.9+** required
* Install dependencies:

  ```bash
  pip install fpdf2
  ```
* Rebuild `.exe` with PyInstaller:

  ```bash
  pyinstaller --onefile questionGeneration.py
  ```

## Output Example

* `questions.txt`

  ```
  12,+,34
  56,-,23
  7,*,8
  ```
* `worksheet.pdf` → Blank worksheet for students
* `worksheet-答案.pdf` → Answer sheet with solutions

