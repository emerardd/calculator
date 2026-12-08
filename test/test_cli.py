"""CLI regressions. Run with a compiled calculator executable."""

import pathlib
import subprocess
import sys
import unittest


EXECUTABLE = pathlib.Path(sys.argv.pop(1)).resolve()


class CalculatorCliTests(unittest.TestCase):
    def run_calculator(self, text):
        result = subprocess.run(
            [str(EXECUTABLE)], input=text, capture_output=True,
            encoding="utf-8", timeout=5, check=True,
        )
        return result.stdout

    def test_signed_int64_boundaries_in_arithmetic(self):
        for expression, expected in [("(2^63)/(2^62)", 2), ("((-2)^63)/(2^62)", -2)]:
            with self.subTest(expression=expression):
                output = self.run_calculator(expression + "\nq\n")
                self.assertIn(f"{expression} = {expected}\n", output)

    def test_overlong_input_is_not_evaluated_or_saved(self):
        expression = "1" + " " * 98 + "+2"
        output = self.run_calculator(expression + "\nhistory\n2+3\nq\n")
        self.assertIn("未计算", output)
        self.assertIn("暂无历史记录", output)
        self.assertNotIn(" = 1", output)
        self.assertIn("2+3 = 5", output)

    def test_exact_limit_with_newline_is_accepted(self):
        expression = " " * 96 + "1+2"
        output = self.run_calculator(expression + "\nq\n")
        self.assertNotIn("超过最大长度", output)
        self.assertIn(expression + " = 3", output)

    def test_exact_limit_at_eof_is_accepted(self):
        expression = " " * 96 + "1+2"
        output = self.run_calculator(expression)
        self.assertNotIn("超过最大长度", output)
        self.assertIn(expression + " = 3", output)

    def test_overlong_input_at_eof_is_rejected(self):
        output = self.run_calculator("1" + " " * 98 + "+2")
        self.assertIn("未计算", output)
        self.assertNotIn(" = 1", output)


if __name__ == "__main__":
    unittest.main()
