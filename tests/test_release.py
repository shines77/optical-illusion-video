"""Run offline in a Git checkout. Ignore build products when checking links."""
import re
import subprocess
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("optical-illusion-video", "optical-illusion-video-en")
REPO = "shines77/optical-illusion-video"


class ReleaseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        cls.files = {Path(s) for s in raw.decode("utf-8").split("\0") if s}
        cls.dirs = {d for f in cls.files for d in f.parents}

    def test_standalone_skills(self):
        roots = [Path("skills") / name for name in SKILLS]
        packages = [{p.relative_to(d) for p in self.files if d in p.parents} for d in roots]
        self.assertEqual(*packages)
        versions = set()
        for d in roots:
            doc = (ROOT / d / "SKILL.md").read_text(encoding="utf-8")
            front = doc.split("---", 2)[1]
            self.assertIn(f"name: {d.name}\n", front)
            self.assertIn(f'https://github.com/{REPO}"', front)
            versions.add(re.search(r'version: "(\d+\.\d+\.\d+)"', front).group(1))
        self.assertEqual(len(versions), 1)
        for path in packages[0]:
            with self.subTest(file=path):
                self.assertNotIn(path.suffix.lower(), {".mp4", ".aac", ".wav"})
                if path.suffix == ".py":
                    sources = [(ROOT / d / path).read_text(encoding="utf-8") for d in roots]
                    self.assertEqual(*sources)
                    compile(sources[0], str(path), "exec")
                if path.suffix in {".py", ".md", ".yaml"}:
                    en = (ROOT / roots[1] / path).read_text(encoding="utf-8")
                    self.assertNotRegex(en, r"[\u3400-\u9fff]")

    def test_readme_navigation(self):
        pages = {p.name for p in self.files if p.parent == Path(".") and p.match("README*.md")}
        self.assertGreaterEqual(len(pages), 12)
        for name in pages:
            with self.subTest(page=name):
                doc = (ROOT / name).read_text(encoding="utf-8")
                nav = next(line for line in doc.splitlines() if line.startswith("| ") and "English" in line)
                self.assertEqual(set(re.findall(r"\]\((README[^)]*\.md)\)", nav)), pages - {name})
                for suffix in ("releases/latest", "stargazers"):
                    self.assertIn(f"](https://github.com/{REPO}/{suffix})", doc)
                for badge in ("v/release", "stars"):
                    self.assertIn(f"img.shields.io/github/{badge}/{REPO}?", doc)
                for animal in ("dog", "gallop"):
                    self.assertIn(f"](examples/vanishing-{animal}-square-v1.aac)", doc)

    def test_local_links(self):
        history = {Path("docs/project-prompt.md"), Path("docs/prompt-logs.md")}
        for path in self.files - history:
            if path.suffix != ".md":
                continue
            doc = (ROOT / path).read_text(encoding="utf-8")
            body = re.sub(r"^```.*?^```", "", doc, flags=re.M | re.S)
            for dest in re.findall(r"\]\(([^)\n]+)\)", body):
                url = urlsplit(dest)
                if url.scheme or not url.path:
                    continue
                with self.subTest(file=path, link=dest):
                    target = (ROOT / path.parent / unquote(url.path)).resolve().relative_to(ROOT)
                    self.assertTrue(target in self.files or target in self.dirs, target)
                    self.assertTrue((ROOT / target).exists(), target)
                    if path.parts[0] == "skills":
                        self.assertEqual(target.parts[:2], path.parts[:2])


if __name__ == "__main__":
    unittest.main()
