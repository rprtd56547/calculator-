import unittest

from calculator import evaluate, format_result


class CalculatorTests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(evaluate("2 + 3 * 4"), 14)
        self.assertEqual(evaluate("(2 + 3) * 4"), 20)
        self.assertEqual(evaluate("10 // 3"), 3)

    def test_constants_and_functions(self):
        self.assertEqual(evaluate("sqrt(16)"), 4)
        self.assertAlmostEqual(evaluate("pi"), 3.141592653589793)

    def test_unary_operators(self):
        self.assertEqual(evaluate("-5 + 2"), -3)

    def test_format_result(self):
        self.assertEqual(format_result(12.0), "12")
        self.assertEqual(format_result(1.25), "1.25")

    def test_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            evaluate("1 / 0")
        with self.assertRaises(ValueError):
            evaluate("__import__('os')")


if __name__ == "__main__":
    unittest.main()
