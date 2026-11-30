"""Guard the agent-facing instruction layer: skill frontmatter and path references.

Broken YAML makes agents silently fall back to the H1 title as the skill description,
and a stale path sends the agent on extra tool calls. Both are cheap to catch here.
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from _common import PROJECT, PROOT, PROJECTS_DIR, list_projects  # noqa: E402

# Skills document the project layout, not one project's files: a path is valid when any project has it.
PROJECT_ROOTS = [PROOT] + [PROJECTS_DIR / p for p in list_projects() if PROJECTS_DIR / p != PROOT]

SKILLS = ROOT / ".agents" / "skills"
DOCS = [ROOT / "AGENTS.md", ROOT / ".agents" / "context.md", *SKILLS.glob("*/SKILL.md"),
        *(ROOT / ".agents" / "rules").glob("*.md"), *(ROOT / ".agents" / "packs").glob("*/README.md")]
# Brand-specific values belong in projects/<p>/project.json; skills use {placeholders} (AGENTS.md §0).
HARDCODED = re.compile(r"sc-domain:[a-z0-9.-]+|https?://www\.dsc\.com\.vn")
# Paths that are produced at runtime or gitignored - allowed to be missing.
OPTIONAL = {".agents/config/gsc-credentials.json", ".agents/config/gsc-token.json",
            ".agents/memory/instincts-archive.proposed.md", "knowledge/3-seo/cta-variants.md",
            "knowledge/raw/ga4/landing-pages.csv", "knowledge/raw/serp/",
            "knowledge/raw/gsc/queries.csv", "knowledge/raw/gsc/pages.csv",
            "knowledge/raw/gsc/cache-meta.json", "knowledge/1-brand/golden.json"}
PATH_RE = re.compile(r"`((?:\.agents|knowledge|scripts|tests|projects/<p>)/[^`\s]+?)`")

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


def frontmatter(text: str) -> str:
    m = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    return m.group(1) if m else ""


class SkillFrontmatterTest(unittest.TestCase):
    @unittest.skipIf(yaml is None, "PyYAML not installed")
    def test_every_skill_has_valid_name_and_description(self):
        for f in sorted(SKILLS.glob("*/SKILL.md")):
            with self.subTest(skill=f.parent.name):
                data = yaml.safe_load(frontmatter(f.read_text(encoding="utf-8")))
                self.assertIsInstance(data, dict, "frontmatter is not a YAML mapping")
                self.assertEqual(data.get("name"), f.parent.name, "name must equal folder name")
                desc = data.get("description") or ""
                self.assertGreaterEqual(len(desc), 40, "description too short to route on")
                self.assertLessEqual(len(desc), 1024, "description over Agent Skills limit")


class PathReferenceTest(unittest.TestCase):
    def test_backticked_repo_paths_exist(self):
        missing = []
        for doc in DOCS:
            for i, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
                for raw in PATH_RE.findall(line):
                    p = raw.rstrip(".,:;)")
                    bases = [ROOT]
                    if p.startswith("projects/<p>/"):  # project file
                        p, bases = p[len("projects/<p>/"):], PROJECT_ROOTS
                    elif p.startswith("knowledge/"):  # = projects/<active>/knowledge (root link may be absent)
                        bases = PROJECT_ROOTS
                    if re.search(r"[<>\[\]*{}]|YYYY|\.\.\.|…", p) or p in OPTIONAL:
                        continue
                    if not any((b / p).exists() for b in bases):
                        missing.append(f"{doc.relative_to(ROOT)}:{i}: {p}")
        self.assertEqual(missing, [], "\n" + "\n".join(missing))

    def test_no_hardcoded_brand_property_in_engine_docs(self):
        hits = [f"{d.relative_to(ROOT)}:{i}: {m.group(0)}" for d in DOCS
                for i, line in enumerate(d.read_text(encoding="utf-8").splitlines(), 1)
                for m in HARDCODED.finditer(line)
                if "Vd dsc:" not in line]  # AGENTS.md §0 explains the placeholders with the dsc values
        self.assertEqual(hits, [], "\n" + "\n".join(hits))


@unittest.skipUnless(PROJECT, "legacy single-project layout")
class ProjectLayoutTest(unittest.TestCase):
    def test_active_project_passes_check(self):
        import project
        self.assertEqual(project.check_one(PROJECT), [])


if __name__ == "__main__":
    unittest.main()
