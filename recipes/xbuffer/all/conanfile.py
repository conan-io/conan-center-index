import os

from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.files import copy, get
from conan.tools.layout import basic_layout
from conan.tools.microsoft import is_msvc
from conan.tools.scm import Version

required_conan_version = ">=2.0.9"


class XBufferConan(ConanFile):
    name = "xbuffer"
    description = ("C++ structs, strings, vectors and maps in one relocatable buffer: change the data "
                   "in place, send the bytes, and the receiver validates and changes them directly. "
                   "No serialization, no IDL.")
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/ximicpp/XBuffer"
    topics = ("serialization", "relocatable", "networking", "game-server", "header-only")
    package_type = "header-library"
    settings = "os", "arch", "compiler", "build_type"
    no_copy_source = True

    # The C++20 field-list path (XBUFFER_RECORD per struct), which needs only the standard
    # library. The C++26 reflection path needs P2996 compilers and pinned Boost/TypeLayout
    # headers and is not packaged here.
    @property
    def _min_cppstd(self):
        return 20

    @property
    def _compilers_minimum_version(self):
        return {"gcc": "13", "clang": "18", "apple-clang": "21", "msvc": "194"}

    @property
    def _little_endian_archs(self):
        return ("x86", "x86_64", "armv7", "armv7hf", "armv7s", "armv7k", "armv8", "armv8_32",
                "armv8.3", "arm64ec", "ppc64le", "riscv64")

    def layout(self):
        basic_layout(self, src_folder="src")

    def package_id(self):
        self.info.clear()

    def validate(self):
        check_min_cppstd(self, self._min_cppstd)
        minimum = self._compilers_minimum_version.get(str(self.settings.compiler))
        if minimum and Version(self.settings.compiler.version) < minimum:
            raise ConanInvalidConfiguration(
                f"{self.ref} requires {self.settings.compiler} {minimum} or newer")
        if str(self.settings.arch) not in self._little_endian_archs:
            # Big-endian hosts are an opt-in extension of the project (contrib/portable),
            # not part of this package.
            raise ConanInvalidConfiguration(f"{self.ref} supports little-endian hosts only")
        if str(self.settings.os) in ("Emscripten", "baremetal"):
            raise ConanInvalidConfiguration(f"{self.ref} needs a host with virtual memory")
        if str(self.settings.os) in ("FreeBSD", "OpenBSD"):
            # The storage layer gains the BSD paths after 2.1.1.
            raise ConanInvalidConfiguration(f"{self.ref} does not support {self.settings.os}")
        if str(self.settings.arch) == "x86" and str(self.settings.os) in ("Linux", "Android"):
            # The i386 System V ABI aligns 8-byte scalars to 4; the layout needs 8, which takes
            # -malign-double -msse2 -mfpmath=sse in every translation unit of the program.
            raise ConanInvalidConfiguration(f"{self.ref} does not support x86 {self.settings.os} without -malign-double")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def build(self):
        pass

    def package(self):
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
        copy(self, "xbuffer*.hpp", self.source_folder, os.path.join(self.package_folder, "include"),
             keep_path=False, excludes=("*/*",))

    def package_info(self):
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []
        self.cpp_info.set_property("cmake_file_name", "XBuffer")
        self.cpp_info.set_property("cmake_target_name", "XBuffer::xbuffer")
        if self.settings.os in ("Linux", "FreeBSD"):
            self.cpp_info.system_libs = ["pthread"]
        if is_msvc(self):
            # XBUFFER_RECORD uses __VA_OPT__, which needs the conforming preprocessor.
            self.cpp_info.cxxflags = ["/Zc:preprocessor", "/Zc:__cplusplus", "/permissive-"]
