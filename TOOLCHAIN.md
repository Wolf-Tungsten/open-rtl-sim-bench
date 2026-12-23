# First-round toolchain

Use the [pinned sources](README.md#get-the-sources) and the [shared elaboration](README.md#reproduce-the-round). These tables record the Linux x86-64 build environment. Simulator installation, downloads and common elaboration happen before timing. Each timed build includes the selected simulator's frontend, model generation, C++ compilation and link.

## Design and verification

| Source | Version or commit | License |
| --- | --- | --- |
| [XiangShan](https://github.com/OpenXiangShan/XiangShan/tree/111107722fb71aede19ef2195212f5605a296b2f) | `111107722f` | MulanPSL-2.0 |
| [Difftest gateway and Verilator host](https://github.com/OpenXiangShan/difftest/tree/ffc83021e3b3ea18139b93717468c96689ff1ff2) | `ffc83021e3` | MulanPSL-2.0 |
| [Difftest GRHSIM host](https://github.com/OpenXiangShan/difftest/tree/70d5c6fbd6cc00c8405a800ffb62bef3616b84f7) | `70d5c6fbd6` | MulanPSL-2.0 |
| [NEMU](https://github.com/OpenXiangShan/NEMU/tree/75ef4aed42da43fe6da78e020398c072d3e4a3c5) | `75ef4aed42` | MulanPSL-2.0 |
| [OpenJDK](https://github.com/openjdk/jdk17u) | 17.0.21.1+2, Ubuntu | GPL-2.0 with Classpath exception |
| [Mill](https://github.com/com-lihaoyi/mill) | 0.12.17 | MIT |
| [Scala](https://github.com/scala/scala) | 2.13.17 | Apache-2.0 |
| [Chisel and compiler plugin](https://github.com/chipsalliance/chisel) | 7.13.0 | Apache-2.0 |
| [firtool-resolver](https://github.com/chipsalliance/llvm-firtool) | 2.1.1 | Apache-2.0 |
| [CIRCT firtool](https://github.com/llvm/circt) | firtool-1.149.0 | Apache-2.0 with LLVM exception |

XiangShan's [build definition](https://github.com/OpenXiangShan/XiangShan/blob/111107722fb71aede19ef2195212f5605a296b2f/build.mill) selects the Chisel dependencies. Its [submodules](https://github.com/OpenXiangShan/XiangShan/blob/111107722fb71aede19ef2195212f5605a296b2f/.gitmodules) include [ready-to-run](https://github.com/OpenXiangShan/ready-to-run/tree/86874aec87c2528a17bb45de431bed7d4e9ab9ce) at `86874aec87`. Use the [exact image and reference hashes](RULES.md#2-what-stays-fixed). The guest workload comes from [nexus-am](https://github.com/OpenXiangShan/nexus-am/tree/e0acf4609821b099d8e30cc62573024c43fe9001/apps/coremark) at `e0acf46098` and carries the EEMBC CoreMark terms. The benchmark reports RTL simulation throughput in guest cycles per host second.

## Simulators and native dependencies

| Source | Version or commit | License |
| --- | --- | --- |
| [Verilator](https://github.com/verilator/verilator/tree/bbb60a403932a9f695cb6ff001ceb73de6ad9234) | 5.054 | LGPL-3.0-only or Artistic-2.0 |
| [GRHSIM](https://github.com/Wolf-Tungsten/grhsim/tree/0697898429dbb7b838cf9f8dfb1f8e2192772096) | 0.3.1 | MIT |
| [Wolvrix](https://github.com/Wolf-Tungsten/wolvrix/tree/5543187435b6b5b4f1e38cd64a763ae5f0632028) | `5543187435` | MulanPSL-2.0 |
| [slang](https://github.com/MikePopoloski/slang/tree/976f2b2f77b381b3d39f11c74367160238526e6d) | `976f2b2f77` | MIT, bundled Boost headers under BSL-1.0 |
| [libfst](https://github.com/gtkwave/libfst/tree/2188498e74e044f6e4371eee78051389f4bdd304) | `2188498e74` | MIT |
| [Mt-KaHyPar](https://github.com/kahypar/mt-kahypar/tree/d22e61437568c151d1d2e04d2d7eced052c41042) | `d22e614375` | MIT |
| [KaHyPar shared resources](https://github.com/kahypar/kahypar-shared-resources/tree/6d5c8e2444e4310667ec1925e995f26179d7ee88) | `6d5c8e2444` | MIT |
| [WHFC](https://github.com/larsgottesbueren/WHFC/tree/51b27ff2c27a4794bfbaa4e8189d38159d249312) | `51b27ff2c2` | MIT |
| [Parlay](https://github.com/cmuparlay/parlaylib/tree/e1f1dc0ccf930492a2723f7fbef8510d35bf57f5) | `e1f1dc0ccf` | MIT |
| [oneTBB](https://github.com/oneapi-src/oneTBB/tree/0c0ff192a2304e114bc9e6557582dfba101360ff) | 2022.0.0 | Apache-2.0 |
| [CLI11](https://github.com/CLIUtils/CLI11/tree/bfffd37e1f804ca4fae1caae106935791696b6a9) | 2.6.1 | BSD-3-Clause |
| [fmt](https://github.com/fmtlib/fmt/tree/e424e3f2e607da02742f73db84873b8084fc714c) | 12.0.0 | MIT |
| [mimalloc](https://github.com/microsoft/mimalloc/tree/fbd8b99c2b828428947d70fdc046bb55609be93e) | 2.2.4 | MIT |
| [hwloc](https://github.com/open-mpi/hwloc) | 2.10.0 | BSD-3-Clause |
| [zlib](https://github.com/madler/zlib) | 1.3 | Zlib |
| [Zstandard](https://github.com/facebook/zstd) | 1.5.5 | BSD-3-Clause or GPL-2.0 |

## Build and measurement tools

| Source | Version | License |
| --- | --- | --- |
| [LLVM Clang, Clang++ and LLD](https://github.com/llvm/llvm-project/tree/1ab49a973e210e97d61e5db6557180dcb92c3e98) | 22.1.2 | Apache-2.0 with LLVM exception |
| [GNU binutils](https://www.gnu.org/software/binutils/) | 2.42 | GPL-3.0-or-later |
| [GCC and runtime libraries](https://gcc.gnu.org/) | GCC 13.3.0; libstdc++, libgcc and libatomic 14.2.0 | GPL-3.0-or-later, GCC runtime exception for libraries |
| [glibc](https://www.gnu.org/software/libc/) | 2.39 | LGPL-2.1-or-later |
| [GNU Make](https://www.gnu.org/software/make/) | 4.3 | GPL-3.0-or-later |
| [Autoconf](https://www.gnu.org/software/autoconf/) | 2.71 | GPL-3.0-or-later |
| [Flex](https://github.com/westes/flex) | 2.6.4 | BSD-style Flex license |
| [Bison](https://www.gnu.org/software/bison/) | 3.8.2 | GPL-3.0-or-later |
| [Perl](https://github.com/Perl/perl5) | 5.38.2 | Artistic or GPL-1.0-or-later |
| [CMake](https://github.com/Kitware/CMake) | 3.28.3 | BSD-3-Clause |
| [Ninja](https://github.com/ninja-build/ninja) | Python distribution 1.13.2 | Apache-2.0 |
| [CPython](https://github.com/python/cpython) | 3.12.3 | PSF-2.0 |
| [pip](https://github.com/pypa/pip) | 24.0 | MIT |
| [scikit-build-core](https://github.com/scikit-build/scikit-build-core) | 1.2.1 | Apache-2.0 |
| [packaging](https://github.com/pypa/packaging) | 26.4 | Apache-2.0 or BSD-2-Clause |
| [pathspec](https://github.com/cpburnz/python-pathspec) | 1.1.1 | MPL-2.0 |
| [Git](https://git-scm.com/) | 2.43.0 | GPL-2.0 |
| [GNU patch](https://www.gnu.org/software/patch/) | 2.7.6 | GPL-3.0-or-later |
| [GNU time](https://www.gnu.org/software/time/) | 1.9 | GPL-3.0-or-later |
| [util-linux taskset](https://github.com/util-linux/util-linux) | 2.39.3 | GPL-2.0-or-later |

Use the [Verilator guide](simulators/verilator/how-to.md) and [GRHSIM guide](simulators/grhsim/how-to.md) for flags and build commands. Clang++ compiles both simulation models and C++ hosts, using GNU ld for the final executables. Wolvrix uses LLD during installation. Difftest also builds its standalone CPU matrix worker with the make variable `CXX` (Clang++ for Verilator, system G++ for GRHSIM). The generated design has no AMU control events and uses no matrix worker at runtime.

The Python runner uses the standard library. It captures external wall time with `time.monotonic_ns()`. Difftest also writes GNU time diagnostics during the build.
