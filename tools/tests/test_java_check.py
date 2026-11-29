"""tools/verify/java_check.py and java_driver.py: the notes' Java solutions are compiled and run."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "verify")]

import java_check  # noqa: E402
import java_driver as jd  # noqa: E402

HAS_JDK = bool(shutil.which("javac") and shutil.which("java"))
TWO_SUM = """class Solution {
    public int[] twoSum(int[] nums, int target) {
        HashMap<Integer, Integer> seen = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            if (seen.containsKey(target - nums[i])) return new int[]{seen.get(target - nums[i]), i};
            seen.put(nums[i], i);
        }
        return new int[]{-1, -1};
    }
}
"""


class DriverTest(unittest.TestCase):
    def test_literals_for_the_supported_types(self):
        self.assertEqual(jd.literal([1, -2], "integer[]"), "new int[]{1, -2}")
        self.assertEqual(jd.literal(["a", 'b"'], "string[]"), 'new String[]{"a", "b\\""}')
        self.assertEqual(jd.literal(5, "long"), "5L")
        self.assertEqual(jd.literal(True, "boolean"), "true")
        self.assertEqual(jd.literal([[1], []], "integer[][]"), "new int[][]{new int[]{1}, new int[]{}}")
        self.assertEqual(jd.literal(["x"], "list<string>"), 'new ArrayList<>(List.of("x"))')
        with self.assertRaises(jd.Unsupported):
            jd.literal([1], "TreeNode")

    def test_only_solution_blocks_are_taken_and_imports_are_hoisted(self):
        text = "```java\nimport java.math.*;\npublic class Solution {}\n```\n\n```java\nclass Helper {}\n```\n"
        blocks = jd.solution_blocks(text)
        self.assertEqual(len(blocks), 1)
        imports, body = jd.split_imports(blocks[0])
        self.assertEqual(imports, "import java.math.*;")
        self.assertIn("class Solution {}", body)
        self.assertNotIn("public class Solution", body)

    def test_void_methods_print_their_first_argument(self):
        entry = {"params": ["integer[]"], "method": "sortColors", "return": "void"}
        self.assertIn("sortColors(a0_0); System.out.println(j(a0_0));", jd.call(entry, [[2, 0]], 0))


@unittest.skipUnless(HAS_JDK, "no JDK on PATH")
class RunTest(unittest.TestCase):
    def run_block(self, block):
        with tempfile.TemporaryDirectory() as tmp:
            return java_check.run_block(1, block, Path(tmp))

    def test_a_correct_solution_passes_every_official_example(self):
        checked, errors = self.run_block(TWO_SUM)
        self.assertEqual(errors, [])
        self.assertGreaterEqual(checked, 3)

    def test_a_wrong_answer_and_a_compile_error_are_reported(self):
        _, errors = self.run_block(TWO_SUM.replace("seen.get(target - nums[i]), i", "0, 0"))
        self.assertTrue(errors and "expected [0, 1], got [0, 0]" in errors[0], errors)
        _, errors = self.run_block(TWO_SUM.replace("return new int[]{-1, -1};", "return 1;"))
        self.assertTrue(errors and "javac failed" in errors[0], errors)


if __name__ == "__main__":
    unittest.main()
