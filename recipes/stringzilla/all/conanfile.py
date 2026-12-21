from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir
import os

required_conan_version = ">=2.1"


class StringZillaConan(ConanFile):
    name = "stringzilla"
    description = (
        "Search, hash, sort, fingerprint, and fuzzy-match strings faster via SWAR, SIMD, and GPGPU"
    )
    license = "Apache-2.0"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/ashvardanian/StringZilla/"
    topics = ("string", "simd", "sse", "avx", "neon", "header-only")
    package_type = "header-library"
    settings = "os", "arch", "compiler", "build_type"

    def layout(self):
        cmake_layout(self, src_folder="src")

    def package_id(self):
        self.info.clear()

    def validate(self):
        check_min_cppstd(self, 11)

    def build_requirements(self):
        self.tool_requires("cmake/[>=3.21]")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["STRINGZILLA_INSTALL"] = True
        tc.cache_variables["STRINGZILLA_BUILD_TEST"] = False
        tc.cache_variables["STRINGZILLA_BUILD_BENCHMARK"] = False
        tc.cache_variables["STRINGZILLA_BUILD_SHARED"] = False
        tc.cache_variables["STRINGZILLAS_BUILD_SHARED"] = False
        tc.cache_variables["STRINGZILLA_BUILD_CUDA"] = False
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()

    def package(self):
        copy(self, "LICENSE", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib"))
        rmdir(self, os.path.join(self.package_folder, "share"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "stringzilla")
        self.cpp_info.set_property("cmake_target_name", "stringzilla::header")
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []
