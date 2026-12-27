from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.files import copy, get
from conan.tools.layout import basic_layout
import os


required_conan_version = ">=2.0"


class KrabsetwConan(ConanFile):
    name = "krabsetw"
    description = "C++ wrapper around the low-level Windows ETW trace consumption functions"
    # Use short name only, conform to SPDX License List: https://spdx.org/licenses/
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/microsoft/krabsetw"
    topics = ("etw", "windows", "tracing", "event-tracing", "header-only")
    package_type = "header-library"
    settings = "os", "arch", "compiler", "build_type"
    # Do not copy sources to build folder for header only projects
    no_copy_source = True

    def layout(self):
        basic_layout(self, src_folder="src")

    # same package ID for any package
    def package_id(self):
        self.info.clear()

    def validate(self):
        if self.settings.compiler.cppstd:
            check_min_cppstd(self, 17)
        if self.settings.os != "Windows":
            raise ConanInvalidConfiguration(f"{self.ref} is only supported on Windows")
        # Upstream README: only x64 and ARM64 are supported, x86 is not
        if self.settings.arch not in ["x86_64", "armv8"]:
            raise ConanInvalidConfiguration(f"{self.ref} only supports x86_64 and armv8 (ARM64)")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    # Suppress warning message about missing build() method when running Conan
    def build(self):
        pass

    def package(self):
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
        # Headers are under krabs/: krabs.hpp and krabs/*.hpp are included as <krabs/...>
        copy(self, "*.hpp", os.path.join(self.source_folder, "krabs"), os.path.join(self.package_folder, "include"), keep_path=True)

    def package_info(self):
        # Folders not used for header-only
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []
        # krabsetw does not compile without UNICODE defined
        self.cpp_info.defines = ["UNICODE"]
        # ETW controller/consumer APIs live in advapi32, TDH in tdh, and ntdll is used by perfinfo_groupmask.hpp
        self.cpp_info.system_libs = ["advapi32", "tdh", "ntdll"]
