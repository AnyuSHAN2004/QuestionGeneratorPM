from dataclasses import dataclass
from typing import List, Tuple, Dict
import random, os
from fpdf import FPDF

# -------------------------------
# Safe input helper
# -------------------------------
def safeInput(prompt: str, allowed: list = None, expect_int: bool = False) -> str | int:
    while True:
        val = input(prompt).strip()

        if allowed is not None:
            if val in allowed:
                return val
            print(f"输入无效。只能选择: {', '.join(map(str, allowed))}")
            continue

        if expect_int:
            try:
                return int(val)
            except ValueError:
                print("输入无效。请输入整数。")
                continue

        return val

# -------------------------------
# GeneratorConfig definition
# -------------------------------
@dataclass
class GeneratorConfig:
    operations: List[str]
    input_range: Tuple[int, int]
    output_range: Tuple[int, int]
    preset_name: str = "Custom"

    def generate_questions(self, num_questions: int, max_attempts: int = None):
        if max_attempts is None:
            max_attempts = num_questions * 20

        seen = set()
        attempts = 0

        while len(seen) < num_questions and attempts < max_attempts:
            attempts += 1
            op = random.choice(self.operations)
            a = random.randint(*self.input_range)
            b = self._sample_second_operand(a, op)
            if b is None:
                continue
            seen.add((a, op, b))

        if len(seen) < num_questions:
            raise RuntimeError(
                f"只生成了 {len(seen)} 道题目 (目标 {num_questions})，请检查范围或运算符设置。"
            )

        self.questions = list(seen)
        return self.questions

    def _sample_second_operand(self, a: int, op: str):
        low_in, high_in = self.input_range
        low_out, high_out = self.output_range

        if op == "+":
            b_min = max(low_in, low_out - a)
            b_max = min(high_in, high_out - a)
        elif op == "-":
            b_min = max(low_in, a - high_out)
            b_max = min(high_in, a - low_out)
        elif op == "*":
            if a == 0:
                return None
            b_min = max(low_in, (low_out + a - 1) // a)
            b_max = min(high_in, high_out // a)
        elif op == "/":
            candidates = []
            for r in range(low_out, high_out + 1):
                if r != 0 and a % r == 0:
                    b = a // r
                    if low_in <= b <= high_in:
                        candidates.append(b)
            return random.choice(candidates) if candidates else None
        else:
            return None

        if b_min > b_max:
            return None
        return random.randint(b_min, b_max)

    def dump(self, filename: str = "questions.txt"):
        if not hasattr(self, "questions") or not self.questions:
            print("没有生成题目，无法保存。")
            return
        with open(filename, "w", encoding="utf-8") as f:
            for a, op, b in self.questions:
                f.write(f"{a},{op},{b}\n")
        print(f"题目已保存到 {filename}")

# -------------------------------
# Presets
# -------------------------------
PRESETS: Dict[str, dict] = {
    "九九乘法表": {"operations": ["*"], "input_range": (1, 9), "output_range": (1, 100)},
    "两位数加减法": {"operations": ["+", "-"], "input_range": (10, 99), "output_range": (1, 99)},
    "三位数加减法": {"operations": ["+", "-"], "input_range": (100, 999), "output_range": (1, 999)},
    "四位数加减法": {"operations": ["+", "-"], "input_range": (1000, 9999), "output_range": (1, 9999)},
    "万以内加减法": {"operations": ["+", "-"], "input_range": (1, 10000), "output_range": (1, 10000)},
}
VALID_OPS = {"+", "-", "*", "/"}

# -------------------------------
# Configurator
# -------------------------------
def configure_generator() -> GeneratorConfig:
    print("=== 可用预设 ===")
    for idx, name in enumerate(PRESETS.keys(), start=1):
        print(f"{idx}. {name}")
    print("0. 自定义配置")

    choice = safeInput("请选择一个预设题型编号 (或输入 0 来自定义): ", expect_int=True)

    if choice == 0:
        # 运算符选择
        while True:
            ops_str = input("请输入运算符 (可用: + - * /，空格分隔): ").strip()
            operations = ops_str.split()
            if operations and all(op in VALID_OPS for op in operations):
                break
            print(f"输入无效。只能使用以下符号: {' '.join(VALID_OPS)}")

        # 数字范围
        in_low = safeInput("请输入题目中数字的最小值: ", expect_int=True)
        in_high = safeInput("请输入题目中数字的最大值: ", expect_int=True)
        while in_low > in_high:
            print("数字范围有问题，下限不能比上限大，请重新输入。")
            in_low = safeInput("请输入题目中数字的最小值: ", expect_int=True)
            in_high = safeInput("请输入题目中数字的最大值: ", expect_int=True)

        # 结果范围
        out_low = safeInput("请输入结果的最小值: ", expect_int=True)
        out_high = safeInput("请输入结果的最大值: ", expect_int=True)
        while out_low > out_high:
            print("结果范围有问题，下限不能比上限大，请重新输入。")
            out_low = safeInput("请输入结果的最小值: ", expect_int=True)
            out_high = safeInput("请输入结果的最大值: ", expect_int=True)

        return GeneratorConfig(
            operations=operations,
            input_range=(in_low, in_high),
            output_range=(out_low, out_high),
            preset_name="自定义"
        )

    else:
        if 1 <= choice <= len(PRESETS):
            name = list(PRESETS.keys())[choice - 1]
            cfg_dict = PRESETS[name]
            return GeneratorConfig(
                operations=cfg_dict["operations"],
                input_range=cfg_dict["input_range"],
                output_range=cfg_dict["output_range"],
                preset_name=name,
            )
        else:
            print("编号无效，请重新输入。")
            return configure_generator()


# -------------------------------
# PDF Generator
# -------------------------------from fpdf import FPDF
import random

def generate_pdfs(
    input_file: str,
    worksheet_file: str,
    answer_file: str,
    title: str = "计算 1",
    cols: int = 3,
    rows: int = 7,
    verify_count: int = 0,
    font_path: str = "C:/Windows/Fonts/simsun.ttc",
    font_name: str = "SimSun",
    font_size: int = 14,
    top_margin: int = 15,
    bottom_margin: int = 15,
    side_margin: int = 10,
):
    # Load questions
    with open(input_file, "r", encoding="utf-8") as f:
        questions = [line.strip().split(",") for line in f if line.strip()]

    # Precompute answers
    for q in questions:
        if len(q) == 3:  # (a, op, b)
            a, op, b = int(q[0]), q[1], int(q[2])
            if op == "+":
                ans = a + b
            elif op == "-":
                ans = a - b
            elif op == "*":
                ans = a * b
            elif op == "/" and b != 0:
                ans = a // b
            else:
                ans = ""
            q.append(str(ans))

    total_questions = len(questions)
    star_indices = set(random.sample(range(total_questions), min(verify_count, total_questions)))

    # Core rendering function
    def render_pdf(output_file: str, with_answers: bool):
        pdf = FPDF()
        pdf.set_auto_page_break(False)
        pdf.add_page()
        pdf.add_font(font_name, "", font_path, uni=True)
        pdf.set_font(font_name, size=font_size)

        def add_page_header():
            pdf.set_y(top_margin)
            header = "答案" if with_answers else ""
            pdf.cell(0, 10, f"练习内容: 《{title}》 {header}", ln=0, align="L")
            if not with_answers:  # name field for student worksheet
                pdf.cell(0, 10, "姓名: ________", ln=1, align="R")
            else:
                pdf.ln(10)
            if verify_count == 0:
                instr = "一、列竖式计算"
            else:
                instr = "一、列竖式计算，带★的题需验算。"
            pdf.cell(0, 10, instr, ln=1, align="L")

        add_page_header()

        usable_top = pdf.get_y()
        usable_bottom = pdf.h - bottom_margin
        row_height = (usable_bottom - usable_top) / rows
        col_width = (pdf.w - 2 * side_margin) / cols
        per_page = cols * rows
        pdf.set_y(usable_top)

        for idx, parts in enumerate(questions):
            star = "★" if idx in star_indices else ""
            a, op, b, ans = parts
            if with_answers:
                q = f"{star}{a} {op} {b} = {ans}"
            else:
                q = f"{star}{a} {op} {b} = "

            x, y = pdf.get_x(), pdf.get_y()
            pdf.multi_cell(col_width, font_size + 2, txt=q, border=0)
            pdf.set_xy(x + col_width, y)

            if (idx + 1) % cols == 0:
                pdf.ln(row_height)

            if (idx + 1) % per_page == 0 and idx + 1 != total_questions:
                pdf.add_page()
                pdf.set_font(font_name, size=font_size)
                add_page_header()
                pdf.set_y(usable_top)

        pdf.output(output_file)
        print(f"PDF 已保存为 {output_file}")

    # Always generate both PDFs
    render_pdf(worksheet_file, with_answers=False)
    render_pdf(answer_file, with_answers=True)


# -------------------------------
# Runner
# -------------------------------
if __name__ == "__main__":
    if os.path.exists("questions.txt"):
        print("=== 检测到题目文件 questions.txt ===")
        print("1. 重新生成问题")
        print("2. 使用已有文件生成 PDF")
        action = safeInput("请选择操作编号: ", allowed=["1", "2"])
    else:
        action = "1"

    if action == "1":
        cfg = configure_generator()
        num = safeInput("请输入要生成的题目数量: ", expect_int=True)
        qs = cfg.generate_questions(num)
        cfg.dump("questions.txt")

    title = safeInput("请输入试卷标题: ")
    verify_count = safeInput("请输入需要验算的题目数量 (0 表示无): ", expect_int=True)
    generate_pdfs("questions.txt", f"{title}.pdf", f"{title}-答案.pdf", title=title, verify_count=verify_count)
