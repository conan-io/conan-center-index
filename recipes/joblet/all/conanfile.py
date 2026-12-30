import os

from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir

required_conan_version = ">=2.0"


class JobletConan(ConanFile):
    name = "joblet"
    description = "A portable, header-only C++20 task scheduler for real-time applications on 64-bit platforms"
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/nfrechette/joblet"
    topics = ("task-scheduler", "job-system", "concurrency", "lock-free", "header-only")
    package_type = "header-library"
    settings = "os", "arch", "compiler", "build_type"
    no_copy_source = True

    def layout(self):
        cmake_layout(self, src_folder="src")

    def package_id(self):
        self.info.clear()

    def validate(self):
        check_min_cppstd(self, 20)
        if self.settings.get_safe("arch") in ("x86", "armv6", "armv7", "armv7hf", "armv7s", "armv7k", "ppc32", "mips", "sparc", "wasm"):
            raise ConanInvalidConfiguration(f"{self.ref} only supports 64-bit architectures for now")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["JOBLET_BUILD_TESTS"] = False
        tc.cache_variables["JOBLET_BUILD_EXAMPLES"] = False
        tc.cache_variables["JOBLET_BUILD_DISPATCH"] = False
        tc.cache_variables["JOBLET_INSTALL"] = True
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()

    def package(self):
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib"))

    def package_info(self):
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []
