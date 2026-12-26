"""Local runner. Pass the folder containing ts/ and java/."""

from pathlib import Path
import sys
import subprocess
import os

home = Path(
    os.environ.get("BENCH_TOOLS", Path(__file__).resolve().parent.parent)
).resolve()


def run(root, lang):
    root = Path(root).resolve()
    if lang == "ts":
        subprocess.run(
            [
                "node",
                "--no-experimental-strip-types",
                home / "node_modules/mocha/bin/mocha.js",
                "test/*.ts",
                "-R",
                "dot",
            ],
            cwd=root / "ts",
            check=True,
        )
    else:
        src = root / "java/com.eclipsesource.json/src"
        classes = root / "classes"
        classes.mkdir(exist_ok=True)
        files = [f.relative_to(src) for f in src.rglob("*.java")]
        cp = str(home / "jars/*")
        subprocess.run(
            [
                home / "jdk/bin/javac",
                "-encoding",
                "UTF-8",
                "--release",
                "8",
                "-cp",
                cp,
                "-d",
                classes,
                *files,
            ],
            cwd=src,
            check=True,
        )
        tests = [
            ".".join(f.with_suffix("").parts[2:])
            for f in files
            if f.name.endswith("_Test.java")
        ]
        subprocess.run(
            [
                home / "jdk/bin/java",
                "--add-opens=java.base/java.lang=ALL-UNNAMED",
                "--add-opens=java.base/java.io=ALL-UNNAMED",
                "-cp",
                str(classes) + os.pathsep + cp,
                "org.junit.runner.JUnitCore",
                *tests,
            ],
            cwd=src,
            check=True,
        )


if __name__ == "__main__":
    for lang in sys.argv[2:] or ["ts", "java"]:
        run(sys.argv[1], lang)
