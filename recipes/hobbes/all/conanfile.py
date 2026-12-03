import os

from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, replace_in_file, rm, rmdir

required_conan_version = ">=2.0.9"


class HobbesConan(ConanFile):
    name = "hobbes"
    description = "A language and an embedded JIT compiler for dynamic expression evaluation, data storage and analysis"
    license = "Apache-2.0"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/morganstanley/hobbes"
    topics = ("jit", "compiler", "llvm", "language", "structured-logging")
    package_type = "static-library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "fPIC": [True, False],
    }
    default_options = {
        "fPIC": True,
    }

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        # hobbes's headers include LLVM's (hobbes/util/llvm.H), so its users compile against them too
        self.requires("llvm-core/19.1.7", transitive_headers=True)
        self.requires("zlib/[>=1.2.11 <2]")
        # For hi's prompt only (and with it, the ncurses that readline draws
        # the terminal with). It is linked into hi and not into the library,
        # so a user of the package neither sees nor links it.
        self.requires("readline/8.2", visible=False)

    def validate(self):
        check_min_cppstd(self, 17)
        if self.settings.os not in ("Linux", "Macos"):
            raise ConanInvalidConfiguration("hobbes builds on Linux and macOS only")
        if self.settings.arch not in ("x86_64", "armv8"):
            raise ConanInvalidConfiguration("hobbes generates code for x86-64 and AArch64 only")
        if self.dependencies["llvm-core"].options.shared:
            raise ConanInvalidConfiguration("hobbes links LLVM statically (llvm-core:shared=False)")

    def build_requirements(self):
        self.tool_requires("cmake/[>=3.19 <4]")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        # the C++ standard is the profile's to set
        replace_in_file(self, os.path.join(self.source_folder, "CMakeLists.txt"),
                        "set(CMAKE_CXX_STANDARD 17)", "")
        # hi uses the terminal only through readline, which brings its own
        # terminal library: nothing here calls curses
        replace_in_file(self, os.path.join(self.source_folder, "CMakeLists.txt"),
                        "find_package(Curses REQUIRED)", "")

    def generate(self):
        deps = CMakeDeps(self)
        deps.generate()

        tc = CMakeToolchain(self)
        # hobbes asks llvm-config which libraries to link and gets them by name
        # (-lLLVMCore ... -lz3 -lxml2 ...), so the linker has to be told where
        # the packages that hold them are
        libdirs = []
        for dep in self.dependencies.host.values():
            libdirs.extend(dep.cpp_info.aggregated_components().libdirs)
        link_dirs = ["-L" + d for d in libdirs]
        tc.extra_exelinkflags.extend(link_dirs)
        tc.extra_sharedlinkflags.extend(link_dirs)
        # find_package(Readline) is answered by the package's own CMake config
        # here, not by hobbes's cmake/FindReadline.cmake, and that doesn't set
        # the variables CMakeLists.txt reads; set them, to the package's target
        readline = self.dependencies["readline"].cpp_info.aggregated_components()
        tc.cache_variables["Readline_INCLUDE_DIRS"] = ";".join(readline.includedirs)
        tc.cache_variables["Readline_LIBRARIES"] = "readline::readline"
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE.md", self.source_folder, os.path.join(self.package_folder, "licenses"))
        copy(self, "NOTICE.md", self.source_folder, os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        # hobbes installs both of its libraries, its test suite and its scripts
        rm(self, "libhobbes.a" if self.options.fPIC else "libhobbes-pic.a",
           os.path.join(self.package_folder, "lib"))
        rm(self, "hobbes-test", os.path.join(self.package_folder, "bin"))
        rmdir(self, os.path.join(self.package_folder, "scripts"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "hobbes")
        self.cpp_info.set_property("cmake_target_name", "hobbes::hobbes")
        self.cpp_info.libs = ["hobbes-pic" if self.options.fPIC else "hobbes"]
        if self.settings.os in ("Linux", "FreeBSD"):
            self.cpp_info.system_libs = ["pthread", "dl", "rt"]
        # the LLVM components CMakeLists.txt asks llvm-config for (ipo, mcjit,
        # orcjit and the native target); llvm-core's own components bring the rest
        target = "AArch64" if self.settings.arch == "armv8" else "X86"
        llvm = ["LLVMipo", "LLVMMCJIT", "LLVMOrcJIT"]
        parts = ["CodeGen", "AsmParser", "Disassembler", "Desc", "Info"]
        if target == "X86":
            # llvm-config's "x86" includes it; AArch64 has no such component
            parts.append("TargetMCA")
        llvm += [f"LLVM{target}{part}" for part in parts]
        self.cpp_info.requires = ["zlib::zlib"] + ["llvm-core::" + lib for lib in llvm]
