"""Run from a folder with ts, java, jdk, node_modules and jars. Use trusted patches only."""

from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from variants import variants

home = Path.cwd()
here = Path(__file__).resolve().parent
bins = home / "jdk/bin"
mods = home / "node_modules"
jars = str(home / "jars/*")
opens = [
    "--add-opens=java.base/java.lang=ALL-UNNAMED",
    "--add-opens=java.base/java.io=ALL-UNNAMED",
]
versions = {
    "ts": "ca071fca1a72e00bc9bb02626c88393eefe63695",
    "java": "5518c876226ae07f8291d6b41209bc3c979f4a55",
}


def cmd(cwd, *args, allow=False):
    p = subprocess.run(
        args,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf8",
        errors="replace",
        timeout=120,
    )
    if p.returncode and not allow:
        raise RuntimeError((args[:3], p.stdout[-1400:]))
    return (p.returncode, p.stdout) if allow else p.stdout


def cp(*parts):
    return os.pathsep.join(map(str, parts))


def compile_java(root, output, files, extra=()):
    output.mkdir(exist_ok=True, parents=True)
    return cmd(
        root,
        bins / "javac",
        "-J-Duser.language=en",
        "--release",
        "8",
        "-Xlint:all",
        "-encoding",
        "UTF-8",
        "-cp",
        cp(*extra, jars),
        "-d",
        output,
        *files,
    )


def suite(root, lang, classes=None, mutant=False):
    if lang == "ts":
        args = [
            "node",
            "--no-experimental-strip-types",
            mods / "mocha/bin/mocha.js",
            "--no-config",
            "--require",
            "ts-node/register/transpile-only" if mutant else "ts-node/register",
            "-u",
            "tdd",
            "-R",
            "dot",
            "--timeout",
            "1000",
            "test/*.ts",
        ]
        pattern = r"(\d+) passing"
    else:
        folder = root / "com.eclipsesource.json/src/test/java"
        tests = [
            ".".join(f.relative_to(folder).with_suffix("").parts)
            for f in sorted(folder.rglob("*_Test.java"))
        ]
        args = [
            bins / "java",
            *opens,
            "-cp",
            cp(*classes, jars),
            "org.junit.runner.JUnitCore",
            *tests,
        ]
        pattern = r"OK \((\d+) tests\)"
    rc, out = cmd(root, *args, allow=True)
    if rc:
        if not mutant or not re.search(r"\d+ failing|Failures: [1-9]", out):
            raise RuntimeError(out[-1200:])
        return [s.strip()[:150] for s in out.splitlines() if re.match(r"^\s*\d+\)", s)][
            :4
        ]
    return int(re.search(pattern, out)[1])


def check(lang, key):
    base = home / lang
    assert cmd(base, "git", "rev-parse", "HEAD").strip() == versions[lang]
    assert not cmd(base, "git", "status", "--porcelain").strip()
    with TemporaryDirectory(dir=home) as tmp:
        td = Path(tmp)
        root = td / lang
        shutil.copytree(base, root, ignore=shutil.ignore_patterns(".git"))
        if key != "base":
            patch = here / "candidates" / f"{key}-{lang}.patch"
            os.environ["GIT_CEILING_DIRECTORIES"] = str(td)
            cmd(root, "git", "apply", "--no-index", "--whitespace=error", patch)
            for line in patch.read_text(encoding="utf8").splitlines():
                if line.startswith("+++ b/"):
                    rel = line[6:]
                    file = root / rel
                    body = file.read_bytes().replace(b"\r\n", b"\n")
                    digest = hashlib.sha256(body).hexdigest()
                    expected = json.loads(
                        (here / "candidates" / f"{key}-{lang}.json").read_text()
                    )
                    assert digest == expected[rel] and body != (
                        base / rel
                    ).read_bytes().replace(b"\r\n", b"\n"), rel
        if lang == "ts":
            lint = cmd(
                root,
                "node",
                mods / "eslint/bin/eslint.js",
                "src/**/*.ts",
                "test/**/*.ts",
                allow=True,
            )
            for config in ["tsconfig.json", "tsconfig.es6.json", "tsconfig.mjs.json"]:
                cmd(root, "node", mods / "typescript/bin/tsc", "-p", config)
            cmd(
                root,
                "node",
                mods / "rollup/dist/bin/rollup",
                "-o",
                "index.mjs",
                "mjs/index.js",
            )
            obs = json.loads(cmd(root, "node", here / "observe.cjs"))
            assert len(obs) == 68
            n = suite(root, lang)
            for f in (base / "src").glob("*.ts"):
                shutil.copy(f, root / "src")
            assert n == suite(root, lang, mutant=True)
        else:
            src = root / "com.eclipsesource.json/src"
            out = td / "bin"
            logs = compile_java(src, out, sorted(src.glob("main/java/**/*.java")))
            cmd(td, bins / "jar", "cf", "lib.jar", "-C", out, ".")
            logs += compile_java(
                src,
                td / "tests",
                sorted(src.glob("test/java/**/*.java")) + [here / "Observe.java"],
                [out],
            )
            lint = (int(bool(logs)), logs)
            obs = cmd(
                td, bins / "java", "-cp", cp(out, td / "tests"), "Observe"
            ).splitlines()
            assert len(obs) == 116
            n = suite(root, lang, [out, td / "tests"])
            upstream = base / "com.eclipsesource.json/src"
            compile_java(
                upstream, td / "original", sorted(upstream.glob("main/java/**/*.java"))
            )
            assert n == suite(root, lang, [td / "original", td / "tests"])
        reference = here / f"{lang}-baseline.json"
        if key == "base":
            reference.write_text(
                json.dumps(obs, ensure_ascii=False) + "\n", encoding="utf8"
            )
        ref = json.loads(reference.read_text(encoding="utf8"))
        indices = ref.keys() if isinstance(ref, dict) else range(len(ref))
        diffs = [i for i in indices if ref[i] != obs[i]]
        killed = {}
        for name, p, source in variants(base, lang):
            f = root / p
            f.write_text(source, encoding="utf8")
            if lang == "java":
                compile_java(root, td / name, [f], [td / "original"])
            result = suite(root, lang, [td / name, td / "original", td / "tests"], True)
            if isinstance(result, int):
                assert result == n
            else:
                assert result
            killed[name] = [] if isinstance(result, int) else result
            shutil.copy(base / p, f)
        return dict(
            tests=n,
            lint=not lint[0],
            log=lint[1],
            diffs=diffs,
            observations=len(obs),
            build=True,
            detected=killed,
            kills=sum(map(bool, killed.values())),
        )


if __name__ == "__main__":
    for key in sys.argv[1:] or ["base", *"ABCDEF"]:
        for lang in versions:
            print(json.dumps({key: {lang: check(lang, key)}}), flush=True)
