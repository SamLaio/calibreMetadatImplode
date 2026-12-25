import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import DEFAULT, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_release


class ReleaseVersionTests(unittest.TestCase):
    def check_cli(self, response=None, expected=None, args=("--next-version",)):
        with (
            patch.multiple(build_release, clean_dist=DEFAULT, build_zip=DEFAULT, build_manifest=DEFAULT) as builds,
            patch.object(build_release, "urlopen", side_effect=[response]) as fetch,
            patch("sys.argv", ["build_release.py", *args]),
            patch("sys.stdout", new_callable=io.StringIO) as output,
        ):
            if expected is None:
                with self.assertRaises(SystemExit) as error:
                    build_release.main()
                self.assertTrue(error.exception.code)
                self.assertEqual(output.getvalue(), "")
            else:
                build_release.main()
                self.assertEqual(output.getvalue(), expected + "\n")
            for action in builds.values():
                action.assert_not_called()
            if args == ("--next-version",):
                fetch.assert_called_once_with(
                    "https://api.github.com/repos/SamLaio/calibreMetadatImplode/releases/latest", timeout=10)
            else:
                fetch.assert_not_called()

    def test_next_version(self):
        for tag, expected in [("v1.3.55", "v1.4.0"), ("v1.4.0", "v1.4.1"),
                              ("v1.4.1", "v1.4.2"), ("v2.12.99", "v2.12.100")]:
            with self.subTest(tag=tag):
                release = dict(tag_name=tag, draft=False, prerelease=False)
                self.check_cli(io.StringIO(json.dumps(release)), expected)

    def test_unconfirmed_release(self):
        release = dict(tag_name="v1.4.0", draft=False, prerelease=False)
        for data in [dict(release, draft=True), dict(release, prerelease=True),
                     dict(release, tag_name="v1.4"), dict(release, tag_name="v1.4.0.1"),
                     dict(release, tag_name="v1.4.0-rc"), {"tag_name": "v1.4.0"}, None]:
            with self.subTest(data=data):
                self.check_cli(io.StringIO(json.dumps(data)))
        self.check_cli(io.StringIO("{"))
        self.check_cli(TimeoutError())

    def test_gitea_version(self):
        for _ in range(2):
            self.check_cli(expected="v1.4.0.1", args=("--gitea-version", "v1.4.0"))
            self.check_cli(expected="v1.4.1.1", args=("--gitea-version", "v1.4.1"))

    def test_invalid_gitea_version(self):
        for values in [(), ("v1.4",), ("v1.4.0.1",), ("1.4.0",), ("v1.4.0-rc",), ("v1.4.0", "extra")]:
            with self.subTest(values=values):
                self.check_cli(args=("--gitea-version", *values))

    def test_unknown_argument(self):
        self.check_cli(args=("--next",))


if __name__ == "__main__":
    unittest.main()
