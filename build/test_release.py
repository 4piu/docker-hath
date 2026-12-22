import json
import unittest

from release import manifest, should_publish, upstream_candidate, validate


def release(version, sha="a" * 64, latest=True):
    return manifest(json.dumps({"version": version, "sha256": sha, "set_latest": latest}))


class ReleaseTests(unittest.TestCase):
    def test_initial_and_unchanged(self):
        self.assertFalse(should_publish(None, release("1.6.6")))
        self.assertFalse(should_publish(release("1.6.6"), release("1.6.6", latest=False)))

    def test_new_version(self):
        self.assertTrue(should_publish(release("1.6.9"), release("1.6.10")))

    def test_reject_downgrade_and_changed_hash(self):
        with self.assertRaises(ValueError):
            should_publish(release("1.6.10"), release("1.6.9"))
        with self.assertRaises(ValueError):
            should_publish(release("1.6.6"), release("1.6.6", "b" * 64))

    def test_version_hint_does_not_use_source_hash(self):
        self.assertEqual(upstream_candidate('version = "1.6.7";\nhash = "wrong-archive";', "1.6.6"), "1.6.7")
        self.assertEqual(upstream_candidate('version = "1.6.6";', "1.6.6"), "")
        self.assertEqual(upstream_candidate('version = "1.6.5";', "1.6.6"), "")
        with self.assertRaises(ValueError):
            upstream_candidate("missing version", "1.6.6")
        with self.assertRaises(ValueError):
            upstream_candidate('version = "1.6.7";\nversion = "9.9.9";', "1.6.6")

    def test_validate(self):
        for values in (
            ("1.6.7\npublish=true", "a" * 64, True),
            ("1.6.7", "bad", True),
            ("1.6.7", "a" * 64, "false"),
        ):
            with self.assertRaises(ValueError):
                validate(*values)
        self.assertEqual(validate("1.6.7-rc1", "A" * 64, False)["sha256"], "a" * 64)


if __name__ == "__main__":
    unittest.main()
