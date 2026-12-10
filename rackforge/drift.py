def clean_lines(config):
    # strip whitespace and skip blank lines and "!" comment lines,
    # those change all the time and don't mean anything
    lines = []
    for line in config.splitlines():
        line = line.strip()
        if line and not line.startswith("!"):
            lines.append(line)
    return lines


def check_drift(intended, running):
    intended_lines = clean_lines(intended)
    running_lines = clean_lines(running)

    # sets make the "is it in there" check fast, the lists keep the original order
    intended_set = set(intended_lines)
    running_set = set(running_lines)

    missing = [line for line in intended_lines if line not in running_set]
    extra = [line for line in running_lines if line not in intended_set]

    return {
        "has_drift": bool(missing or extra),
        "missing": missing,
        "extra": extra,
    }


if __name__ == "__main__":
    import sys

    # usage: python -m rackforge.drift intended.cfg running.cfg
    with open(sys.argv[1]) as f:
        intended = f.read()
    with open(sys.argv[2]) as f:
        running = f.read()

    report = check_drift(intended, running)
    if not report["has_drift"]:
        print("no drift")
    for line in report["missing"]:
        print(f"- {line}")
    for line in report["extra"]:
        print(f"+ {line}")
