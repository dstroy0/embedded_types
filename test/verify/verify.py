# embedded_types - Copyright (C) 2026 Douglas Quigg (dstroy0) <dquigg123@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later WITH AdditionRef-Game-exception OR LicenseRef-Commercial OR LicenseRef-Educational
"""harness.py verify: each suite built by every toolchain on this host, its behavior and its lowering compared.

For each suite chosen, by header or by tag, and each toolchain present:

  behavior   the cases of the suite, its Unity runner and Unity built at -O2 and run; each case must pass under each
             toolchain, and the optimizer of each toolchain sees the headers inside the cases
  ir         clang only: the suite emitted as LLVM IR and lowered from it, its objects' instructions compared with the
             direct compile's function by function, and the suite run again on the build lowered from the IR
  gimple     gcc rows only: the optimized GIMPLE of each source of the suite, retained beside the disassembly
  disasm     each object of the suite disassembled with llvm-objdump, a listing per function and its instruction count
  barriers   each fence and barrier instruction of each function, by toolchain, from the same disassembly
  ghidra     each object of the suite analyzed and decompiled by Ghidra headless in WSL, a .c per function

The PowerPC rows, gcc-ppc64le and gcc-ppc64, build for the two byte orders with the cross compilers of GNU. Their
programs run under the emulator of QEMU for programs of one user. Such a row is present where the host has its compiler
and its emulator. An emulator on x86 has the memory order of x86, and it proves nothing of the order of a real part.
So for the atomics and the turnstile, barriers.tsv carries the weight of a PowerPC row: it shows each lwsync, sync and
isync that the arms of the C11 order give.

The headers have no translation unit of their own. Each suite compiles them into its cases, and the object of the
cases holds each function of a header that the compiler did not inline. Unity and the runner build with the suite,
and the listings leave them out.

Everything lands in one run under build/, verify-<stamp>/<header>/<toolchain>/. The functions.tsv there holds each
function's instruction count under every toolchain and Ghidra's count beside it. A function that one toolchain
inlined or lowered differently reads off one table. The barriers.tsv beside it holds one row for each function and
toolchain with a fence or barrier in its code.

A suite with a .cu of kernels needs nvcc and the part, and the run leaves it out with a note.
"""

import os
import re
import shutil
import subprocess

# The groups --tag names. A header sits under every tag its job falls in.
TAGS = {
    "base": ["embed_clock", "embed_compiler_directives", "embed_types"],
    "lane": ["embed_dispatch_layout", "embed_lane"],
    "sync": ["embed_atomic", "embed_ticket_ring", "embed_turnstile"],
}

# The sources that a suite builds beside its cases, and the defines it sets: the same as its CMakeLists.txt.
THREADS = ["test/support/host_threads.c"]
WAITS = ["test/support/host_threads.c", "test/support/host_wait.c"]
SUITES = {
    "embed_atomic": (THREADS, []),
    "embed_clock": ([], ["EMBED_CLOCK_HZ=48000000u", "EMBED_CLOCK_SOURCE=EMBED_CLOCK_CALLER"]),
    "embed_compiler_directives": (["test/unit/test_embed_compiler_directives/weak_zero_read.c",
                                   "test/unit/test_embed_compiler_directives/weak_call_read.c",
                                   "test/unit/test_embed_compiler_directives/weak_call_strong.c"], []),
    "embed_ticket_ring": (WAITS, []),
    "embed_turnstile": (WAITS, []),
}

# Unity turns off its 64-bit assertions on a target with 32-bit pointers. The suites check 64-bit values on every
# target, so each build turns them on.
DEFINES = ["UNITY_SUPPORT_64", "_CRT_SECURE_NO_WARNINGS"]

# The wall clock of one run of a suite, in seconds
RUN_SECONDS = 600

# The fence and barrier instructions of each target: PowerPC, x86, Arm and s390x. A lock prefix on x86 is a full
# barrier, and so is a compare-and-swap on s390x
BARRIER = re.compile(r"^(lwsync|hwsync|sync|isync|eieio|mfence|lfence|sfence|lock|dmb|dsb|isb|bcr\s+1[45],|cs|csg)\b")

GHIDRA = "~/ghidra/ghidra_12.1.2_PUBLIC/support/analyzeHeadless"
# The Ghidra project of each object goes on the ext4 file system of WSL, and the run deletes it at the end
GHIDRA_PROJECT = "~/build/embedded_types/ghidra"


class Toolchain:
    """One compiler: how to call it, how it names an object and a program, and how it links."""

    def __init__(self, name, cc, style, extra, gimple=False, runners=()):
        self.name = name
        self.cc = cc
        self.style = style
        self.extra = extra
        self.gimple = gimple
        # The names of the emulator that runs the programs of another target. The host runs its own with none
        self.runners = runners
        self.env = None

    def runner(self):
        return next((found for found in map(shutil.which, self.runners) if found is not None), None)

    def present(self):
        return shutil.which(self.cc) is not None and (not self.runners or self.runner() is not None)

    def play(self, program):
        emulator = self.runner()
        return run_tool(([emulator] if emulator is not None else []) + [program], timeout=RUN_SECONDS)

    def object_name(self, folder, source):
        stem = os.path.splitext(os.path.basename(source))[0]
        return os.path.join(folder, stem + (".obj" if self.style == "msvc" else ".o"))

    def compile(self, includes, source, out, defines, extra=()):
        if self.style == "msvc":
            cmd = [self.cc, "/nologo", "/c", "/std:c11", "/O2", "/Z7", "/W3"] + self.extra
            cmd += ["/I" + path for path in includes] + ["/D" + define for define in defines]
            cmd += list(extra) + ["/Fo" + out, source]
        else:
            cmd = [self.cc, "-c", "-std=c11", "-O2", "-g"] + self.extra
            cmd += ["-I" + path for path in includes] + ["-D" + define for define in defines]
            cmd += list(extra) + ["-o", out, source]
        return run_tool(cmd, self.env)

    def link(self, objects, out):
        if self.style == "msvc":
            cmd = [self.cc, "/nologo", "/Fe" + out] + objects + ["synchronization.lib"]
        else:
            # The emulator has no loader of its target, and so its programs hold their libraries
            cmd = [self.cc, "-o", out] + (["-static"] if self.runners else []) + objects
            cmd += ["-lsynchronization"] if os.name == "nt" else ["-lm", "-lpthread"]
        return run_tool(cmd, self.env)


def run_tool(cmd, env=None, timeout=None):
    return subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=timeout)


def toolchains(msvc_env):
    chains = [
        Toolchain("clang", "clang", "gnu", []),
        # GNU ld on PE-COFF retains a weak default's offset in its section as an addend on every reference. A
        # definition that replaces the default then lands that many bytes off. A section for each definition puts
        # every default at offset 0
        Toolchain("gcc", "gcc", "gnu", ["-ffunction-sections", "-fdata-sections"] if os.name == "nt" else [],
                  gimple=True),
        Toolchain("gcc-ppc64le", "powerpc64le-linux-gnu-gcc", "gnu", [], gimple=True,
                  runners=("qemu-ppc64le", "qemu-ppc64le-static")),
        # The first ABI of ELF names the descriptor of a function and not its code. A section for each function gives
        # the disassembly its name
        Toolchain("gcc-ppc64", "powerpc64-linux-gnu-gcc", "gnu", ["-ffunction-sections"], gimple=True,
                  runners=("qemu-ppc64", "qemu-ppc64-static")),
        Toolchain("clang-cl", "clang-cl", "msvc", ["/clang:-std=c11"]),
        Toolchain("msvc", "cl", "msvc", []),
    ]
    for chain in chains:
        if chain.style == "msvc":
            chain.env = msvc_env
    return chains


def suites_chosen(root, headers, tags):
    """The suites to verify, by header name, and the device suites that the run leaves out."""
    unit = os.path.join(root, "test", "unit")
    every, device = [], []
    for entry in sorted(os.listdir(unit)):
        folder = os.path.join(unit, entry)
        if not (entry.startswith("test_") and os.path.isfile(os.path.join(folder, entry + ".c"))):
            continue
        if any(name.endswith(".cu") for name in os.listdir(folder)):
            device.append(entry[len("test_"):])
        else:
            every.append(entry[len("test_"):])
    chosen = list(headers or [])
    for tag in tags or []:
        if tag not in TAGS:
            raise SystemExit("verify: no tag %s; the tags are %s" % (tag, ", ".join(sorted(TAGS))))
        chosen += TAGS[tag]
    if not chosen:
        chosen = every
    unknown = [name for name in chosen if name not in every]
    if unknown:
        raise SystemExit("verify: no host suite %s" % ", ".join(unknown))
    return sorted(set(chosen)), device


def disassembled(objdump, obj):
    """Each function's instructions, mnemonic and operands with the addresses taken out."""
    r = run_tool([objdump, "-d", "--no-show-raw-insn", "--no-leading-addr", obj])
    functions = {}
    name = None
    for line in r.stdout.splitlines():
        head = re.match(r"^\s*(?:[0-9a-f]+\s+)?<([^>]+)>:\s*$", line)
        if head:
            # Code with no symbol of its own has the name of its section, which holds the name of the function
            name = re.sub(r"^\.text\.(?:unlikely\.|hot\.|startup\.)?(?=.)", "", head.group(1))
            functions.setdefault(name, [])
            continue
        if name and line.startswith((" ", "\t")) and line.strip():
            text = re.sub(r"\b0x[0-9a-f]+\b|<[^>]*>", "#", line.strip())
            functions[name].append(re.sub(r"\s+", " ", text))
    return functions


def wsl_path(path):
    path = os.path.abspath(path).replace("\\", "/")
    return "/mnt/%s%s" % (path[0].lower(), path[2:]) if re.match(r"^[A-Za-z]:", path) else path


def ghidra_decompiled(root, obj, out):
    """Ghidra headless over one object, every function decompiled into out. On Windows it runs in WSL."""
    os.makedirs(out, exist_ok=True)
    script_dir = os.path.join(root, "test", "verify")
    line = "mkdir -p %s && %s %s verify -import '%s' -scriptPath '%s' -postScript DecompileAll.java '%s' -deleteProject" \
        % (GHIDRA_PROJECT, GHIDRA, GHIDRA_PROJECT, wsl_path(obj), wsl_path(script_dir), wsl_path(out))
    cmd = ["wsl", "-e", "bash", "-lc", line] if os.name == "nt" else ["bash", "-lc", line]
    r = run_tool(cmd)
    summary = {}
    table = os.path.join(out, "functions.tsv")
    if os.path.isfile(table):
        with open(table, encoding="utf-8") as rows:
            next(rows, None)
            for row in rows:
                cells = row.rstrip("\n").split("\t")
                if len(cells) >= 4:
                    summary[cells[0]] = int(cells[3])
    return r.returncode == 0 and os.path.isfile(table), summary


def last_line(completed):
    """Unity's count of tests, failures and ignored cases, or the last line of a run that ended before it."""
    lines = (completed.stdout + completed.stderr).strip().splitlines()
    counted = [line for line in lines if re.match(r"^\d+ Tests \d+ Failures \d+ Ignored", line)]
    if counted:
        return counted[-1]
    return lines[-1] if lines else ""


def barriers(lines):
    """The count of each fence and barrier instruction in the listing of one function, as text, or '' for none."""
    found = {}
    for line in lines:
        match = BARRIER.match(line)
        if match:
            mnemonic = match.group(1).split()[0]
            found[mnemonic] = found.get(mnemonic, 0) + 1
    return " ".join("%s=%d" % (mnemonic, count) for mnemonic, count in sorted(found.items()))


def suite_run(chain, program):
    """Run one suite program, under the emulator of the chain where it has one, and hand back its verdict and the
    last line of its report."""
    try:
        played = chain.play(program)
    except subprocess.TimeoutExpired:
        return False, "stopped at %d seconds" % RUN_SECONDS
    return played.returncode == 0, last_line(played)


def verify(root, run_root, unity_src, headers, tags, use_ghidra, objdump, msvc_env):
    every_chain = toolchains(msvc_env)
    chains = [chain for chain in every_chain if chain.present()]
    absent = [chain.name for chain in every_chain if not chain.present()]
    suites, device = suites_chosen(root, headers, tags)
    os.makedirs(run_root, exist_ok=True)
    print("verify: %s, toolchains %s%s" % (", ".join(suites), ", ".join(c.name for c in chains),
                                          (", absent " + ", ".join(absent)) if absent else ""))
    if device:
        print("verify: %s left out, a device suite needs nvcc and the part" % ", ".join(device))
    failures = []
    clang = next((chain for chain in chains if chain.name == "clang"), None)

    for header in suites:
        print("== %s" % header)
        suite_dir = os.path.join(root, "test", "unit", "test_" + header)
        header_root = os.path.join(run_root, header)
        extra_sources, extra_defines = SUITES.get(header, ([], []))
        listed = [os.path.join(suite_dir, "test_" + header + ".c")] + \
                 [os.path.join(root, path) for path in extra_sources]
        sources = listed + [os.path.join(suite_dir, "unity_runner.c"), os.path.join(unity_src, "unity.c")]
        includes = [os.path.join(root, "include"), os.path.join(root, "test", "support"), unity_src, suite_dir]
        defines = DEFINES + extra_defines
        counts = {}
        fenced = []

        for chain in chains:
            folder = os.path.join(header_root, chain.name)
            os.makedirs(folder, exist_ok=True)
            objects = []
            for source in sources:
                obj = chain.object_name(folder, source)
                r = chain.compile(includes, source, obj, defines)
                if r.returncode != 0:
                    failures.append("%s %s: %s does not compile" % (header, chain.name, os.path.basename(source)))
                    print("  %-11s behavior FAILED to compile %s" % (chain.name, os.path.basename(source)))
                    for line in (r.stdout + r.stderr).strip().splitlines()[:4]:
                        print("      " + line)
                    objects = None
                    break
                objects.append(obj)
            if objects is None:
                continue
            program = os.path.join(folder, "test_" + header + ".exe")
            r = chain.link(objects, program)
            if r.returncode != 0:
                failures.append("%s %s: the suite does not link" % (header, chain.name))
                print("  %-11s behavior FAILED to link" % chain.name)
                for line in (r.stdout + r.stderr).strip().splitlines()[:6]:
                    print("      " + line)
            else:
                passed, report = suite_run(chain, program)
                print("  %-11s behavior %s  %s" % (chain.name, "ok" if passed else "FAILED", report))
                if not passed:
                    failures.append("%s %s: %s" % (header, chain.name, report[:200]))

            for source in listed:
                obj = chain.object_name(folder, source)
                if chain.gimple:
                    gimple = os.path.join(folder, "gimple")
                    os.makedirs(gimple, exist_ok=True)
                    chain.compile(includes, source, chain.object_name(gimple, source), defines,
                                  ["-fdump-tree-optimized", "-dumpdir", gimple + os.sep])
                listing = disassembled(objdump, obj)
                with open(os.path.join(folder, os.path.basename(obj) + ".dis"), "w", encoding="utf-8") as out:
                    for function, lines in sorted(listing.items()):
                        out.write("%s:\n%s\n\n" % (function, "\n".join("    " + line for line in lines)))
                for function, lines in listing.items():
                    counts.setdefault(function, {})[chain.name] = len(lines)
                    fences = barriers(lines)
                    if fences:
                        fenced.append((function, chain.name, fences))
                if use_ghidra:
                    done, summary = ghidra_decompiled(root, obj, os.path.join(folder, "ghidra",
                                                                              os.path.basename(obj)))
                    if not done:
                        failures.append("%s %s: ghidra did not decompile %s" % (header, chain.name,
                                                                                 os.path.basename(obj)))
                    for function, instructions in summary.items():
                        counts.setdefault(function, {})[chain.name + ":ghidra"] = instructions

        if clang is not None:
            failures += ir_compared(header, header_root, clang, includes, defines, sources, listed, objdump)

        columns = sorted({column for row in counts.values() for column in row})
        with open(os.path.join(header_root, "functions.tsv"), "w", encoding="utf-8") as table:
            table.write("function\t%s\n" % "\t".join(columns))
            for function in sorted(counts):
                table.write("%s\t%s\n" % (function, "\t".join(str(counts[function].get(c, "")) for c in columns)))
        with open(os.path.join(header_root, "barriers.tsv"), "w", encoding="utf-8") as table:
            table.write("function\ttoolchain\tbarriers\n")
            for function, name, fences in sorted(fenced):
                table.write("%s\t%s\t%s\n" % (function, name, fences))
        differing = [function for function, row in counts.items() if len({row.get(c.name) for c in chains}) > 1]
        print("  functions %d, instruction counts differing across toolchains in %d, %d rows of barriers" %
              (len(counts), len(differing), len(fenced)))

    print("verify: run in %s" % run_root)
    if failures:
        print("%d failures:" % len(failures))
        for failure in failures:
            print("  " + failure)
        return 1
    return 0


def ir_compared(header, header_root, clang, includes, defines, sources, listed, objdump):
    """The suite lowered from clang's IR: its functions against the direct compile's, then its run.

    Hands back the failures of the suite under this arm.
    """
    direct_folder = os.path.join(header_root, "clang")
    ir_folder = os.path.join(header_root, "clang-ir")
    os.makedirs(ir_folder, exist_ok=True)
    lowered_objects = []
    for source in sources:
        stem = os.path.splitext(os.path.basename(source))[0]
        ll = os.path.join(ir_folder, stem + ".ll")
        # The use lists retained in the text, since the code generator breaks ties by them and the text drops them
        # by default
        clang.compile(includes, source, ll, defines, ["-S", "-emit-llvm", "-Xclang", "-emit-llvm-uselists"])
        lowered = os.path.join(ir_folder, stem + ".o")
        # The IR is the optimizer's output already, and so the lowering runs the code generator alone. The
        # middle end run a second time over it is a different program from the direct compile's
        run_tool(["clang", "-c", "-O2", "-g", "-Xclang", "-disable-llvm-passes", ll, "-o", lowered])
        lowered_objects.append(lowered)

    mismatched = []
    for source in listed:
        direct_obj = clang.object_name(direct_folder, source)
        lowered_obj = clang.object_name(ir_folder, source)
        stem = os.path.splitext(os.path.basename(source))[0]
        if not (os.path.isfile(direct_obj) and os.path.isfile(lowered_obj)):
            mismatched.append("%s (no object)" % stem)
            continue
        direct = disassembled(objdump, direct_obj)
        lowered = disassembled(objdump, lowered_obj)
        for function in sorted(set(direct) | set(lowered)):
            if direct.get(function) != lowered.get(function):
                mismatched.append(function)
    print("  clang       ir       %s" % ("ok, every function lowers from the IR as the direct compile does"
                                      if not mismatched else
                                      "DIFFERS in %d functions: %s" % (len(mismatched), ", ".join(mismatched[:6]))))
    failures = []
    if mismatched:
        failures.append("%s: the IR lowers differently from the direct compile in %s" %
                        (header, ", ".join(mismatched[:6])))

    program = os.path.join(ir_folder, "test_" + header + "_from_ir.exe")
    if all(os.path.isfile(obj) for obj in lowered_objects) and clang.link(lowered_objects, program).returncode == 0:
        passed, report = suite_run(clang, program)
        print("  clang       ir run   %s  %s" % ("ok" if passed else "FAILED", report))
        if not passed:
            failures.append("%s: the build lowered from the IR fails: %s" % (header, report[:200]))
    else:
        failures.append("%s: the build lowered from the IR does not link" % header)
    return failures
