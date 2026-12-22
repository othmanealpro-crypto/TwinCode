from pathlib import Path

from twincode.extract import extract_project, _extract_clike, _extract_python
from twincode.embed import split_identifiers


def test_python():
    src = 'class A:\n    def m(self, x):\n        """doc"""\n        return helper(x)\n\ndef helper(x):\n    return x\n'
    syms = {s.qualname: s for s in _extract_python("p", "a.py", src)}
    assert set(syms) == {"A", "A.m", "helper"}
    assert syms["A.m"].kind == "method" and syms["A.m"].doc == "doc"
    assert "helper" in syms["A.m"].calls


def test_java():
    src = '''public class PatientService {
    // Sauvegarde un patient
    public Patient save(Patient p) {
        if (p == null) { throw new IllegalArgumentException("x"); }
        return repo.save(p);
    }
}'''
    syms = {s.qualname: s for s in _extract_clike("p", "P.java", src, "java")}
    assert "PatientService.save" in syms
    assert syms["PatientService.save"].doc == "Sauvegarde un patient"
    assert "if" not in syms and "IllegalArgumentException" not in syms


def test_dart_and_js():
    dart = "class W extends StatelessWidget {\n  Widget build(BuildContext c) {\n    return Text('a');\n  }\n  int get n => 1;\n}\n"
    assert "W.build" in {s.qualname for s in _extract_clike("p", "w.dart", dart, "dart")}
    js = "const add = (a, b) => a + b;\nfunction show(el) { el.classList.add('x'); }\n"
    names = {s.name for s in _extract_clike("p", "a.js", js, "javascript")}
    assert {"add", "show"} <= names


def test_split_identifiers():
    assert split_identifiers("getPatientById") == "get patient by id"


def test_skips_build_dirs(tmp_path: Path):
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "x.js").write_text("function a() { return 1 }")
    (tmp_path / "src.js").write_text("function b() { return 1 }")
    assert [s.name for s in extract_project("p", tmp_path)] == ["b"]
