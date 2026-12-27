from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir
import os

required_conan_version = ">=2.0"


class EmlkitConan(ConanFile):
    name = "emlkit"
    description = ("Fast, dependency-free C++20 machine learning library with a "
                   "scikit-learn-style API, pluggable execution backends and autograd.")
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/Aditya7129p/emlkit"
    topics = ("machine-learning", "scikit-learn", "linear-algebra", "autograd",
              "neural-networks", "cpp20", "no-dependencies")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
    }
    default_options = {
        "shared": False,
        "fPIC": True,
    }

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")

    def layout(self):
        cmake_layout(self, src_folder="src")

    def validate(self):
        check_min_cppstd(self, 20)

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        # Only the library itself: no CLI, tests, benchmarks, examples, C API.
        tc.variables["EML_BUILD_CLI"] = False
        tc.variables["EML_BUILD_TESTS"] = False
        tc.variables["EML_BUILD_BENCHMARKS"] = False
        tc.variables["EML_BUILD_EXAMPLES"] = False
        tc.variables["EML_BUILD_C_API"] = False
        tc.variables["EML_WITH_GTEST"] = False
        tc.variables["EML_WITH_GBENCH"] = False
        # The std::thread fallback is portable; OpenMP stays opt-in for
        # consumers who want it.
        tc.variables["EML_USE_OPENMP"] = False
        tc.generate()
        CMakeDeps(self).generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", self.source_folder,
             os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "eml")
        self.cpp_info.set_property("cmake_target_name", "eml::eml")
        self.cpp_info.libs = ["eml"]
        if self.settings.os in ("Linux", "FreeBSD"):
            self.cpp_info.system_libs = ["pthread", "m"]
