"""Made after the reading: record_tables.py prints the per-unit table for L1 and C1 only. This prints it for L3, L5 and L7
(registration c671c95 §5 G4, §6) with the generator's own functions. It reads the reading files and writes none."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read_all as ra  # noqa: E402
import record_tables as rt  # noqa: E402

OUT = os.path.join(ra.WORK, "record")
LEFT_OUT = ("screen_F0", "screen_tol7", "face_rule")


def section(names=LEFT_OUT, out_dir=OUT):
    want = rt.launch_lines()
    runs, reads = {}, {}
    for code, name in ra.RUNS.items():
        runs[code], reads[code] = rt._load_run(code, ra.WORK, out_dir, (), want[name])
    result = rt.build(ra.WORK, out_dir)
    result["units"] = {n: rt._units(n, runs, reads) for n in names}
    text = rt.markdown(result)
    return text[text.index("## Per unit (descriptive)"):]


if __name__ == "__main__":
    print(section())
