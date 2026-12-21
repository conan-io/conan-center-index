from conan import ConanFile
from conan.tools.cmake import CMakeToolchain, CMakeDeps, CMake, cmake_layout
from conan.tools.files import get, copy, rmdir
from conan.tools.build import check_min_cppstd
from conan.tools.microsoft import is_msvc

import os

required_conan_version = ">2.0"


class fastgltf(ConanFile):
    name = "fastgltf"
    description = "A modern C++20 glTF 2.0 library focused on speed, correctness, and usability"
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/spnda/fastgltf"
    topics = ("gltf", "simd", "cpp20")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
        "use_64bit_float": [True, False],
    }
    default_options = {
        "shared": False,
        "fPIC": True,
        "use_64bit_float": False,
    }

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")

    def layout(self):
        cmake_layout(self, src_folder='src')

    def requirements(self):
        self.requires("simdjson/[>=5 <6]")
        self.requires("simdutf/[>=9 <10]")

    def validate(self):
        check_min_cppstd(self, 20)

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)

        tc.cache_variables["FASTGLTF_USE_64BIT_FLOAT"] = self.options.use_64bit_float
        # Never fetch dependencies at build time, use the Conan ones
        tc.cache_variables["FASTGLTF_DOWNLOAD_SIMDJSON"] = False
        tc.cache_variables["FASTGLTF_DOWNLOAD_SIMDUTF"] = False

        tc.generate()
        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        cmake = CMake(self)
        cmake.install()
        copy(self, "LICENSE*", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))

    def package_info(self):
        self.cpp_info.libs = ["fastgltf"]

        # Upstream links onecore PRIVATE for simdjson's padded_memory_map (VirtualAlloc2/MapViewOfFile3).
        # For a static lib that dependency propagates to consumers.
        if is_msvc(self) and not self.options.shared and self.settings.os == "Windows":
            self.cpp_info.system_libs.append("onecore")

        if self.options.use_64bit_float:
            self.cpp_info.defines.append("FASTGLTF_USE_64BIT_FLOAT=1")
